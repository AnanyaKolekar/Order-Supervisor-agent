from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.runtime import AgentRuntime
from app.agents.types import AgentContext
from app.core.logging import get_logger
from app.models import FinalReport, Instruction, MemoryEntry, TimelineEntry, ToolExecution, WorkflowRun
from app.repositories import RunRepository, SupervisorRepository
from app.schemas import EventCreate, InstructionCreate, RunCreate, RunStatus
from app.services.temporal_service import TemporalService

logger = get_logger(__name__)


class SupervisorService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = SupervisorRepository(session)

    async def create(self, data):
        return await self.repo.create(data)

    async def get(self, supervisor_id: UUID):
        return await self.repo.get_by_id(supervisor_id)

    async def list_all(self):
        return await self.repo.list_all()

    async def update(self, supervisor_id: UUID, data):
        return await self.repo.update(supervisor_id, data)

    async def delete(self, supervisor_id: UUID):
        await self.repo.delete(supervisor_id)


class RunService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = RunRepository(session)
        self.supervisor_repo = SupervisorRepository(session)
        self.temporal = TemporalService()
        self.runtime = AgentRuntime()

    async def create_run(self, data: RunCreate) -> WorkflowRun:
        supervisor = await self.supervisor_repo.get_by_id(data.supervisor_id)
        order = await self.repo.create_order(data.order.model_dump())

        workflow_id = f"order-supervisor-{order.external_id}-{order.id.hex[:8]}"
        run = WorkflowRun(
            supervisor_id=supervisor.id,
            order_id=order.id,
            temporal_workflow_id=workflow_id,
            status=RunStatus.PENDING,
        )
        run = await self.repo.create_run(run)

        supervisor_config = {
            "id": str(supervisor.id),
            "name": supervisor.name,
            "base_prompt": supervisor.base_prompt,
            "default_wake_policy": supervisor.default_wake_policy.value,
            "available_tools": supervisor.available_tools,
            "llm_model": supervisor.llm_model,
            "temperature": supervisor.temperature,
            "aggressiveness": supervisor.aggressiveness,
        }
        order_data = {
            "id": str(order.id),
            "external_id": order.external_id,
            "customer_name": order.customer_name,
            "customer_email": order.customer_email,
            "order_total": order.order_total,
            "order_status": order.order_status,
            "metadata_json": order.metadata_json,
        }

        await self.temporal.start_workflow(
            workflow_id=workflow_id,
            run_id=str(run.id),
            supervisor_config=supervisor_config,
            order_data=order_data,
        )

        run.status = RunStatus.RUNNING
        run.started_at = datetime.now(timezone.utc)
        await self.session.flush()

        logger.info("workflow_started", run_id=str(run.id), workflow_id=workflow_id)
        return await self.repo.get_by_id(run.id)

    async def get_run(self, run_id: UUID) -> WorkflowRun:
        return await self.repo.get_by_id(run_id)

    async def list_runs(self, status: RunStatus | None = None) -> list[WorkflowRun]:
        return await self.repo.list_all(status)

    async def ingest_event(self, run_id: UUID, event: EventCreate) -> dict:
        run = await self.repo.get_by_id(run_id)
        classification = self.runtime.classify_wake(
            event.event_type.value,
            event.payload,
            run.supervisor.default_wake_policy.value,
        )

        await self.repo.add_timeline_entry(
            TimelineEntry(
                run_id=run.id,
                event=event.event_type.value,
                source=event.source,
                decision=f"Wake: {classification.should_wake} ({classification.reason})",
                notes=str(event.payload)[:500] if event.payload else None,
            )
        )

        should_wake = classification.should_wake or event.event_type.value == "delivered"
        if should_wake:
            await self.temporal.signal_workflow(
                run.temporal_workflow_id,
                "incoming_event",
                {
                    "event_id": event.event_id,
                    "event_type": event.event_type.value,
                    "payload": event.payload,
                    "source": event.source,
                },
            )
            await self.repo.increment_counter(run.id, "wake_count")
            return {"stored": True, "woke_workflow": True, "classification": asdict(classification)}

        return {"stored": True, "woke_workflow": False, "classification": asdict(classification)}

    async def inject_instruction(self, run_id: UUID, data: InstructionCreate) -> Instruction:
        run = await self.repo.get_by_id(run_id)
        instruction = await self.repo.add_instruction(
            Instruction(run_id=run.id, content=data.content)
        )
        await self.temporal.signal_workflow(
            run.temporal_workflow_id,
            "user_instruction",
            {"content": data.content},
        )
        logger.info("instruction_injected", run_id=str(run_id))
        return instruction

    async def pause_run(self, run_id: UUID) -> WorkflowRun:
        run = await self.repo.get_by_id(run_id)
        await self.temporal.signal_workflow(run.temporal_workflow_id, "pause", {})
        run.status = RunStatus.PAUSED
        await self.session.flush()
        return run

    async def resume_run(self, run_id: UUID) -> WorkflowRun:
        run = await self.repo.get_by_id(run_id)
        await self.temporal.signal_workflow(run.temporal_workflow_id, "resume", {})
        run.status = RunStatus.RUNNING
        await self.session.flush()
        return run

    async def terminate_run(self, run_id: UUID) -> WorkflowRun:
        run = await self.repo.get_by_id(run_id)
        await self.temporal.terminate_workflow(run.temporal_workflow_id, "Terminated by user")
        run.status = RunStatus.TERMINATED
        run.completed_at = datetime.now(timezone.utc)
        await self.session.flush()
        return run

    async def get_summary(self, run_id: UUID) -> FinalReport | None:
        run = await self.repo.get_by_id(run_id)
        return run.final_report

    async def get_metrics(self) -> dict:
        return await self.repo.get_metrics()

    async def persist_workflow_state(
        self,
        run_id: str,
        context_data: dict[str, Any],
        tool_results: list[dict],
        final_report: dict | None = None,
        status: str | None = None,
    ) -> None:
        run = await self.repo.get_by_id(UUID(run_id))

        for result in tool_results:
            tool_name = result.get("tool", "unknown")
            await self.repo.add_timeline_entry(
                TimelineEntry(
                    run_id=run.id,
                    event=f"tool_executed:{tool_name}",
                    source="agent",
                    tool_executed=tool_name,
                    notes=str(result.get("result", ""))[:500],
                )
            )
            await self.repo.add_tool_execution(
                ToolExecution(
                    run_id=run.id,
                    tool_name=tool_name,
                    input_json=result.get("input"),
                    output_json=result.get("result"),
                    success=result.get("success", True),
                )
            )
            await self.repo.increment_counter(run.id, "tool_call_count")
            if tool_name == "escalate_issue":
                await self.repo.increment_counter(run.id, "escalation_count")

        memory_snapshot = context_data.get("memory_snapshot", context_data)
        run.last_wake_reason = memory_snapshot.get("last_wake_reason")
        if status == "sleeping":
            run.agent_state = "sleeping"
            hours = memory_snapshot.get("last_wake_hours")
            run.next_wake_at = datetime.now(timezone.utc) + timedelta(hours=hours) if hours else None
        elif final_report:
            run.agent_state = "completed"
            run.next_wake_at = None
        for mem in memory_snapshot.get("working_memory", [])[-3:]:
            await self.repo.add_memory_entry(
                MemoryEntry(run_id=run.id, memory_type="working", content=mem)
            )
            await self.repo.increment_counter(run.id, "memory_update_count")

        if memory_snapshot.get("rolling_summary"):
            existing = [m for m in run.memory_entries if m.memory_type == "rolling_summary"]
            if not existing or existing[-1].content != memory_snapshot["rolling_summary"]:
                await self.repo.add_memory_entry(
                    MemoryEntry(
                        run_id=run.id,
                        memory_type="rolling_summary",
                        content=memory_snapshot["rolling_summary"],
                    )
                )

        if final_report:
            await self.repo.save_final_report(
                FinalReport(
                    run_id=run.id,
                    summary=final_report["summary"],
                    actions_taken=final_report["actions_taken"],
                    timeline_summary=final_report["timeline_summary"],
                    memory_summary=final_report["memory_summary"],
                    key_learnings=final_report["key_learnings"],
                    recommendations=final_report["recommendations"],
                    final_status=final_report["final_status"],
                )
            )
            run.status = RunStatus.COMPLETED
            run.completed_at = datetime.now(timezone.utc)
        elif status:
            try:
                run.status = RunStatus(status)
            except ValueError:
                pass

        await self.session.flush()
