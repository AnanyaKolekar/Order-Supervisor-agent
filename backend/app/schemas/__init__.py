from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class WakePolicy(str, Enum):
    AGGRESSIVE = "aggressive"
    BALANCED = "balanced"
    CONSERVATIVE = "conservative"


class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SLEEPING = "sleeping"
    PAUSED = "paused"
    COMPLETED = "completed"
    TERMINATED = "terminated"
    FAILED = "failed"


class EventType(str, Enum):
    ORDER_CREATED = "order_created"
    PAYMENT_CONFIRMED = "payment_confirmed"
    PAYMENT_FAILED = "payment_failed"
    SHIPMENT_CREATED = "shipment_created"
    SHIPMENT_DELAYED = "shipment_delayed"
    DELIVERED = "delivered"
    REFUND_REQUESTED = "refund_requested"
    CUSTOMER_MESSAGE_RECEIVED = "customer_message_received"
    NO_UPDATE_FOR_N_HOURS = "no_update_for_n_hours"
    UNKNOWN_EVENT = "unknown_event"


AVAILABLE_TOOLS = [
    "send_customer_message",
    "create_internal_note",
    "escalate_issue",
    "mark_order_for_review",
    "schedule_wake_up",
    "close_workflow",
]


class SupervisorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    base_prompt: str = Field(min_length=1)
    default_wake_policy: WakePolicy = WakePolicy.BALANCED
    available_tools: list[str] = Field(default_factory=lambda: AVAILABLE_TOOLS.copy())
    llm_model: str = "llama-3.3-70b-versatile"
    temperature: float = Field(default=0.3, ge=0.0, le=2.0)
    aggressiveness: int = Field(default=5, ge=1, le=10)


class SupervisorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    base_prompt: str | None = Field(default=None, min_length=1)
    default_wake_policy: WakePolicy | None = None
    available_tools: list[str] | None = None
    llm_model: str | None = None
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    aggressiveness: int | None = Field(default=None, ge=1, le=10)


class SupervisorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    base_prompt: str
    default_wake_policy: WakePolicy
    available_tools: list[str]
    llm_model: str
    temperature: float
    aggressiveness: int
    created_at: datetime
    updated_at: datetime


class OrderCreate(BaseModel):
    external_id: str
    customer_name: str
    customer_email: str
    order_total: float = 0.0
    order_status: str = "created"
    metadata_json: dict | None = None


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    external_id: str
    customer_name: str
    customer_email: str
    order_total: float
    order_status: str
    metadata_json: dict | None
    created_at: datetime


class RunCreate(BaseModel):
    supervisor_id: UUID
    order: OrderCreate


class RunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    supervisor_id: UUID
    order_id: UUID
    temporal_workflow_id: str
    status: RunStatus
    wake_count: int
    tool_call_count: int
    escalation_count: int
    memory_update_count: int
    started_at: datetime | None
    completed_at: datetime | None
    agent_state: str
    last_wake_reason: str | None
    next_wake_at: datetime | None
    created_at: datetime
    order: OrderResponse | None = None
    supervisor: SupervisorResponse | None = None


class EventCreate(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    event_type: EventType
    payload: dict | None = None
    source: str = "external"


class InstructionCreate(BaseModel):
    content: str = Field(min_length=1)


class TimelineEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    run_id: UUID
    timestamp: datetime
    event: str
    source: str
    decision: str | None
    tool_executed: str | None
    notes: str | None


class MemoryEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    run_id: UUID
    memory_type: str
    content: str
    metadata_json: dict | None
    created_at: datetime


class InstructionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    run_id: UUID
    content: str
    injected_at: datetime


class ToolExecutionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    run_id: UUID
    tool_name: str
    input_json: dict | None
    output_json: dict | None
    success: bool
    executed_at: datetime


class FinalReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    run_id: UUID
    summary: str
    actions_taken: list
    timeline_summary: str
    memory_summary: str
    key_learnings: list
    recommendations: list
    final_status: str
    generated_at: datetime


class RunDetailResponse(RunResponse):
    timeline_entries: list[TimelineEntryResponse] = Field(default_factory=list)
    memory_entries: list[MemoryEntryResponse] = Field(default_factory=list)
    instructions: list[InstructionResponse] = Field(default_factory=list)
    tool_executions: list[ToolExecutionResponse] = Field(default_factory=list)
    final_report: FinalReportResponse | None = None


class DashboardMetrics(BaseModel):
    running_orders: int
    sleeping_workflows: int
    completed_orders: int
    average_workflow_duration_seconds: float
    tool_calls: int
    escalations: int
    wake_count: int
    memory_updates: int


class MessageResponse(BaseModel):
    message: str
