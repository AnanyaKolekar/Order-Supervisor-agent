from dataclasses import dataclass, field
from datetime import timedelta
from typing import Any

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from app.activities import generate_final_report, persist_workflow_state, run_ai_inference


@dataclass
class PendingEvent:
    event_id: str
    event_type: str
    payload: dict | None = None
    source: str = "external"


@workflow.defn(name="OrderSupervisorWorkflow")
class OrderSupervisorWorkflow:
    def __init__(self) -> None:
        self.context_state: dict[str, Any] = {
            "working_memory": [],
            "rolling_summary": "",
            "pending_tasks": [],
            "user_instructions": [],
            "timeline": [],
        }
        self.pending_events: list[PendingEvent] = []
        self.processed_event_ids: set[str] = set()
        self.last_wake_reason = "workflow_started"
        self.is_paused: bool = False
        self.manual_resume_pending: bool = False
        self.should_terminate: bool = False
        self.accumulated_tool_results: list[dict] = []

    @workflow.run
    async def run(
        self,
        run_id: str,
        supervisor_config: dict,
        order_data: dict,
    ) -> dict:
        workflow.logger.info(f"Workflow started for run {run_id}")

        await self._process_inference(
            run_id, supervisor_config, order_data,
            trigger="workflow_started",
            event_type="order_created",
        )

        while not self.should_terminate:
            if self.is_paused:
                await workflow.wait_condition(lambda: not self.is_paused or self.should_terminate)
                if self.should_terminate:
                    break
                continue

            next_wake_hours = self.context_state.get("last_wake_hours", 4.0)
            await workflow.wait_condition(
                lambda: len(self.pending_events) > 0 or self.manual_resume_pending or self.should_terminate or self.is_paused,
                timeout=timedelta(hours=next_wake_hours),
            )

            if self.should_terminate:
                break

            if self.is_paused:
                continue

            if self.manual_resume_pending:
                self.manual_resume_pending = False
                await self._process_inference(run_id, supervisor_config, order_data, trigger="manual_resume")
            elif not self.pending_events:
                workflow.logger.info("Timer expired, waking workflow")
                await self._process_inference(
                    run_id, supervisor_config, order_data,
                    trigger="scheduled_timer",
                )
                if self.context_state.get("should_close"):
                    self.should_terminate = True
                continue

            while self.pending_events:
                event = self.pending_events.pop(0)
                if event.event_id in self.processed_event_ids:
                    continue
                self.processed_event_ids.add(event.event_id)
                await self._process_inference(
                    run_id, supervisor_config, order_data,
                    trigger="event_signal",
                    event_type=event.event_type,
                    event_payload=event.payload,
                )
                if event.event_type == "delivered":
                    self.context_state["terminal_event"] = "delivered"
                    self.should_terminate = True
                    break

            if self.context_state.get("should_close"):
                self.should_terminate = True

        final_status = "terminated" if self.should_terminate else "completed"
        if self.context_state.get("terminal_event") == "delivered" or self.context_state.get("should_close"):
            final_status = "completed"

        report = await workflow.execute_activity(
            generate_final_report,
            args=[run_id, supervisor_config, order_data, self.context_state, final_status],
            start_to_close_timeout=timedelta(minutes=2),
            retry_policy=RetryPolicy(maximum_attempts=3),
        )

        await workflow.execute_activity(
            persist_workflow_state,
            args=[run_id, self.context_state, self.accumulated_tool_results, final_status, report],
            start_to_close_timeout=timedelta(minutes=2),
            retry_policy=RetryPolicy(maximum_attempts=3),
        )

        workflow.logger.info(f"Workflow completed for run {run_id}")
        return report

    async def _process_inference(
        self,
        run_id: str,
        supervisor_config: dict,
        order_data: dict,
        trigger: str,
        event_type: str | None = None,
        event_payload: dict | None = None,
    ) -> None:
        result = await workflow.execute_activity(
            run_ai_inference,
            args=[run_id, supervisor_config, order_data, self.context_state, trigger, event_type, event_payload],
            start_to_close_timeout=timedelta(minutes=5),
            retry_policy=RetryPolicy(maximum_attempts=3),
        )

        self.context_state = result["context_state"]
        self.last_wake_reason = trigger
        self.context_state["last_wake_reason"] = trigger
        self.context_state["last_wake_hours"] = result["next_wake_hours"]
        self.context_state["should_close"] = result["should_close"]
        self.accumulated_tool_results.extend(result["tool_results"])

        await workflow.execute_activity(
            persist_workflow_state,
            args=[run_id, self.context_state, result["tool_results"], "sleeping", None],
            start_to_close_timeout=timedelta(minutes=2),
            retry_policy=RetryPolicy(maximum_attempts=3),
        )

    @workflow.signal
    async def incoming_event(self, payload: dict) -> None:
        workflow.logger.info(f"Signal received: incoming_event - {payload.get('event_type')}")
        self.pending_events.append(
            PendingEvent(
                event_id=payload.get("event_id", ""),
                event_type=payload.get("event_type", "unknown_event"),
                payload=payload.get("payload"),
                source=payload.get("source", "external"),
            )
        )

    @workflow.signal
    async def user_instruction(self, payload: dict) -> None:
        content = payload.get("content", "")
        workflow.logger.info(f"User instruction received: {content[:50]}")
        instructions = self.context_state.setdefault("user_instructions", [])
        instructions.append(content)

    @workflow.signal
    async def pause(self, payload: dict) -> None:
        workflow.logger.info("Workflow paused")
        self.is_paused = True

    @workflow.signal
    async def resume(self, payload: dict) -> None:
        workflow.logger.info("Workflow resumed")
        self.is_paused = False
        self.manual_resume_pending = True

    @workflow.query
    def get_state(self) -> dict:
        return {
            "context_state": self.context_state,
            "pending_events": len(self.pending_events),
            "is_paused": self.is_paused,
            "last_wake_reason": self.last_wake_reason,
        }
