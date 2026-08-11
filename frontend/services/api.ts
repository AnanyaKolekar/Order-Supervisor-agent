import { API_URL } from "@/lib/utils";
import type {
  DashboardMetrics,
  EventType,
  FinalReport,
  Instruction,
  RunDetail,
  Supervisor,
  WorkflowRun,
} from "@/types";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || "Request failed");
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  getMetrics: () => request<DashboardMetrics>("/api/metrics"),

  listSupervisors: () => request<Supervisor[]>("/api/supervisors"),
  getSupervisor: (id: string) => request<Supervisor>(`/api/supervisors/${id}`),
  createSupervisor: (data: Partial<Supervisor>) =>
    request<Supervisor>("/api/supervisors", { method: "POST", body: JSON.stringify(data) }),
  updateSupervisor: (id: string, data: Partial<Supervisor>) =>
    request<Supervisor>(`/api/supervisors/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteSupervisor: (id: string) =>
    request<void>(`/api/supervisors/${id}`, { method: "DELETE" }),

  listRuns: (status?: string) =>
    request<WorkflowRun[]>(`/api/runs${status ? `?status=${status}` : ""}`),
  getRun: (id: string) => request<RunDetail>(`/api/runs/${id}`),
  createRun: (data: { supervisor_id: string; order: Record<string, unknown> }) =>
    request<WorkflowRun>("/api/runs", { method: "POST", body: JSON.stringify(data) }),
  pauseRun: (id: string) => request<WorkflowRun>(`/api/runs/${id}/pause`, { method: "POST" }),
  resumeRun: (id: string) => request<WorkflowRun>(`/api/runs/${id}/resume`, { method: "POST" }),
  terminateRun: (id: string) => request<WorkflowRun>(`/api/runs/${id}/terminate`, { method: "POST" }),

  sendEvent: (runId: string, event_type: EventType, payload?: Record<string, unknown>, event_id?: string) =>
    request<{ stored: boolean; woke_workflow: boolean }>(`/api/runs/${runId}/events`, {
      method: "POST",
      body: JSON.stringify({ event_id, event_type, payload, source: "dashboard" }),
    }),

  injectInstruction: (runId: string, content: string) =>
    request<Instruction>(`/api/runs/${runId}/instructions`, {
      method: "POST",
      body: JSON.stringify({ content }),
    }),

  getSummary: (runId: string) => request<FinalReport>(`/api/runs/${runId}/summary`),
};
