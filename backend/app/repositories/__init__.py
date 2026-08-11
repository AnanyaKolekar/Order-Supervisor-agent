from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import NotFoundError
from app.models import (
    FinalReport,
    Instruction,
    MemoryEntry,
    Order,
    Supervisor,
    TimelineEntry,
    ToolExecution,
    WorkflowRun,
)
from app.schemas import RunStatus, SupervisorCreate, SupervisorUpdate


class SupervisorRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, data: SupervisorCreate) -> Supervisor:
        supervisor = Supervisor(**data.model_dump())
        self.session.add(supervisor)
        await self.session.flush()
        await self.session.refresh(supervisor)
        return supervisor

    async def get_by_id(self, supervisor_id: UUID) -> Supervisor:
        result = await self.session.execute(select(Supervisor).where(Supervisor.id == supervisor_id))
        supervisor = result.scalar_one_or_none()
        if not supervisor:
            raise NotFoundError("Supervisor", str(supervisor_id))
        return supervisor

    async def list_all(self) -> list[Supervisor]:
        result = await self.session.execute(select(Supervisor).order_by(Supervisor.created_at.desc()))
        return list(result.scalars().all())

    async def update(self, supervisor_id: UUID, data: SupervisorUpdate) -> Supervisor:
        supervisor = await self.get_by_id(supervisor_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(supervisor, key, value)
        await self.session.flush()
        await self.session.refresh(supervisor)
        return supervisor

    async def delete(self, supervisor_id: UUID) -> None:
        supervisor = await self.get_by_id(supervisor_id)
        await self.session.delete(supervisor)


class RunRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_order(self, order_data: dict) -> Order:
        order = Order(**order_data)
        self.session.add(order)
        await self.session.flush()
        await self.session.refresh(order)
        return order

    async def create_run(self, run: WorkflowRun) -> WorkflowRun:
        self.session.add(run)
        await self.session.flush()
        await self.session.refresh(run)
        return run

    async def get_by_id(self, run_id: UUID) -> WorkflowRun:
        result = await self.session.execute(
            select(WorkflowRun)
            .options(
                selectinload(WorkflowRun.order),
                selectinload(WorkflowRun.supervisor),
                selectinload(WorkflowRun.timeline_entries),
                selectinload(WorkflowRun.memory_entries),
                selectinload(WorkflowRun.instructions),
                selectinload(WorkflowRun.tool_executions),
                selectinload(WorkflowRun.final_report),
            )
            .where(WorkflowRun.id == run_id)
        )
        run = result.scalar_one_or_none()
        if not run:
            raise NotFoundError("Run", str(run_id))
        return run

    async def list_all(self, status: RunStatus | None = None) -> list[WorkflowRun]:
        query = (
            select(WorkflowRun)
            .options(selectinload(WorkflowRun.order), selectinload(WorkflowRun.supervisor))
            .order_by(WorkflowRun.created_at.desc())
        )
        if status:
            query = query.where(WorkflowRun.status == status)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update_status(self, run_id: UUID, status: RunStatus) -> WorkflowRun:
        run = await self.get_by_id(run_id)
        run.status = status
        await self.session.flush()
        return run

    async def increment_counter(self, run_id: UUID, field: str, amount: int = 1) -> None:
        run = await self.get_by_id(run_id)
        current = getattr(run, field, 0)
        setattr(run, field, current + amount)
        await self.session.flush()

    async def add_timeline_entry(self, entry: TimelineEntry) -> TimelineEntry:
        self.session.add(entry)
        await self.session.flush()
        return entry

    async def add_memory_entry(self, entry: MemoryEntry) -> MemoryEntry:
        self.session.add(entry)
        await self.session.flush()
        return entry

    async def add_instruction(self, instruction: Instruction) -> Instruction:
        self.session.add(instruction)
        await self.session.flush()
        return instruction

    async def add_tool_execution(self, execution: ToolExecution) -> ToolExecution:
        self.session.add(execution)
        await self.session.flush()
        return execution

    async def save_final_report(self, report: FinalReport) -> FinalReport:
        self.session.add(report)
        await self.session.flush()
        return report

    async def get_metrics(self) -> dict:
        running = await self.session.scalar(
            select(func.count()).select_from(WorkflowRun).where(WorkflowRun.status == RunStatus.RUNNING)
        )
        sleeping = await self.session.scalar(
            select(func.count()).select_from(WorkflowRun).where(WorkflowRun.status == RunStatus.SLEEPING)
        )
        completed = await self.session.scalar(
            select(func.count()).select_from(WorkflowRun).where(WorkflowRun.status == RunStatus.COMPLETED)
        )
        tool_calls = await self.session.scalar(
            select(func.coalesce(func.sum(WorkflowRun.tool_call_count), 0)).select_from(WorkflowRun)
        )
        escalations = await self.session.scalar(
            select(func.coalesce(func.sum(WorkflowRun.escalation_count), 0)).select_from(WorkflowRun)
        )
        wake_count = await self.session.scalar(
            select(func.coalesce(func.sum(WorkflowRun.wake_count), 0)).select_from(WorkflowRun)
        )
        memory_updates = await self.session.scalar(
            select(func.coalesce(func.sum(WorkflowRun.memory_update_count), 0)).select_from(WorkflowRun)
        )

        avg_duration = await self.session.scalar(
            select(
                func.coalesce(
                    func.avg(
                        func.extract("epoch", WorkflowRun.completed_at - WorkflowRun.started_at)
                    ),
                    0,
                )
            ).where(WorkflowRun.completed_at.is_not(None), WorkflowRun.started_at.is_not(None))
        )

        return {
            "running_orders": running or 0,
            "sleeping_workflows": sleeping or 0,
            "completed_orders": completed or 0,
            "average_workflow_duration_seconds": float(avg_duration or 0),
            "tool_calls": int(tool_calls or 0),
            "escalations": int(escalations or 0),
            "wake_count": int(wake_count or 0),
            "memory_updates": int(memory_updates or 0),
        }
