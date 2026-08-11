export type WakePolicy = "aggressive" | "balanced" | "conservative";
export type RunStatus = "pending" | "running" | "sleeping" | "paused" | "completed" | "terminated" | "failed";

export type EventType =
  | "order_created"
  | "payment_confirmed"
  | "payment_failed"
  | "shipment_created"
  | "shipment_delayed"
  | "delivered"
  | "refund_requested"
  | "customer_message_received"
  | "no_update_for_n_hours"
  | "unknown_event";

export interface Supervisor {
  id: string;
  name: string;
  description: string | null;
  base_prompt: string;
  default_wake_policy: WakePolicy;
  available_tools: string[];
  llm_model: string;
  temperature: number;
  aggressiveness: number;
  created_at: string;
  updated_at: string;
}

export interface Order {
  id: string;
  external_id: string;
  customer_name: string;
  customer_email: string;
  order_total: number;
  order_status: string;
  metadata_json: Record<string, unknown> | null;
  created_at: string;
}

export interface WorkflowRun {
  id: string;
  supervisor_id: string;
  order_id: string;
  temporal_workflow_id: string;
  status: RunStatus;
  wake_count: number;
  tool_call_count: number;
  escalation_count: number;
  memory_update_count: number;
  started_at: string | null;
  completed_at: string | null;
  agent_state: string;
  last_wake_reason: string | null;
  next_wake_at: string | null;
  created_at: string;
  order?: Order;
  supervisor?: Supervisor;
}

export interface TimelineEntry {
  id: string;
  run_id: string;
  timestamp: string;
  event: string;
  source: string;
  decision: string | null;
  tool_executed: string | null;
  notes: string | null;
}

export interface MemoryEntry {
  id: string;
  run_id: string;
  memory_type: string;
  content: string;
  metadata_json: Record<string, unknown> | null;
  created_at: string;
}

export interface Instruction {
  id: string;
  run_id: string;
  content: string;
  injected_at: string;
}

export interface ToolExecution {
  id: string;
  run_id: string;
  tool_name: string;
  input_json: Record<string, unknown> | null;
  output_json: Record<string, unknown> | null;
  success: boolean;
  executed_at: string;
}

export interface FinalReport {
  id: string;
  run_id: string;
  summary: string;
  actions_taken: string[];
  timeline_summary: string;
  memory_summary: string;
  key_learnings: string[];
  recommendations: string[];
  final_status: string;
  generated_at: string;
}

export interface RunDetail extends WorkflowRun {
  timeline_entries: TimelineEntry[];
  memory_entries: MemoryEntry[];
  instructions: Instruction[];
  tool_executions: ToolExecution[];
  final_report: FinalReport | null;
}

export interface DashboardMetrics {
  running_orders: number;
  sleeping_workflows: number;
  completed_orders: number;
  average_workflow_duration_seconds: number;
  tool_calls: number;
  escalations: number;
  wake_count: number;
  memory_updates: number;
}

export const AVAILABLE_TOOLS = [
  "send_customer_message",
  "create_internal_note",
  "escalate_issue",
  "mark_order_for_review",
  "schedule_wake_up",
  "close_workflow",
];

export const EVENT_TYPES: EventType[] = [
  "order_created",
  "payment_confirmed",
  "payment_failed",
  "shipment_created",
  "shipment_delayed",
  "delivered",
  "refund_requested",
  "customer_message_received",
  "no_update_for_n_hours",
  "unknown_event",
];
