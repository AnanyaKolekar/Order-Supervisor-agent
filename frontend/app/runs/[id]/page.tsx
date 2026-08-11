"use client";

import { use } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/services/api";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { TimelineCard } from "@/components/timeline-card";
import { MemoryCard } from "@/components/memory-card";
import { EventInjector } from "@/components/event-injector";
import { InstructionPanel } from "@/components/instruction-panel";
import { WorkflowControls } from "@/components/workflow-controls";

export default function RunDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);

  const { data: run, isLoading, error } = useQuery({
    queryKey: ["run", id],
    queryFn: () => api.getRun(id),
    refetchInterval: 5000,
  });

  if (isLoading) return <p className="text-slate-400">Loading run details...</p>;
  if (error || !run) return <p className="text-red-500">Failed to load run.</p>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">{run.order?.external_id || "Run Details"}</h1>
          <p className="text-slate-500">{run.order?.customer_name} — {run.supervisor?.name}</p>
        </div>
        <Badge status={run.status} />
      </div>

      <div className="grid gap-4 sm:grid-cols-4">
        <Card><CardContent className="pt-6"><p className="text-2xl font-bold">{run.wake_count}</p><p className="text-xs text-slate-500">Wakes</p></CardContent></Card>
        <Card><CardContent className="pt-6"><p className="text-2xl font-bold">{run.tool_call_count}</p><p className="text-xs text-slate-500">Tool Calls</p></CardContent></Card>
        <Card><CardContent className="pt-6"><p className="text-2xl font-bold">{run.escalation_count}</p><p className="text-xs text-slate-500">Escalations</p></CardContent></Card>
        <Card><CardContent className="pt-6"><p className="text-2xl font-bold">{run.memory_update_count}</p><p className="text-xs text-slate-500">Memory Updates</p></CardContent></Card>
      </div>
      <div className="grid gap-4 sm:grid-cols-4 text-sm">
        <Card><CardContent className="pt-4"><p className="text-slate-500">Workflow state</p><p className="font-medium">{run.status}</p></CardContent></Card>
        <Card><CardContent className="pt-4"><p className="text-slate-500">Agent state</p><p className="font-medium">{run.agent_state}</p></CardContent></Card>
        <Card><CardContent className="pt-4"><p className="text-slate-500">Last wake</p><p className="font-medium">{run.last_wake_reason || "—"}</p></CardContent></Card>
        <Card><CardContent className="pt-4"><p className="text-slate-500">Next wake</p><p className="font-medium">{run.next_wake_at ? new Date(run.next_wake_at).toLocaleString() : "—"}</p></CardContent></Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-4 lg:col-span-2">
          <div>
            <h2 className="mb-3 text-xl font-semibold">Timeline</h2>
            <div className="space-y-3">
              {run.timeline_entries.length === 0 ? (
                <p className="text-slate-400">No timeline entries yet.</p>
              ) : (
                run.timeline_entries.map((e) => <TimelineCard key={e.id} entry={e} />)
              )}
            </div>
          </div>

          <div>
            <h2 className="mb-3 text-xl font-semibold">Memory</h2>
            <div className="space-y-3">
              {run.memory_entries.length === 0 ? (
                <p className="text-slate-400">No memory entries yet.</p>
              ) : (
                run.memory_entries.map((e) => <MemoryCard key={e.id} entry={e} />)
              )}
            </div>
          </div>

          {run.instructions.length > 0 && (
            <div>
              <h2 className="mb-3 text-xl font-semibold">Instructions</h2>
              <div className="space-y-2">
                {run.instructions.map((i) => (
                  <Card key={i.id}><CardContent className="py-3 text-sm">{i.content}</CardContent></Card>
                ))}
              </div>
            </div>
          )}

          {run.final_report && (
            <Card>
              <CardHeader><CardTitle>Final Report</CardTitle></CardHeader>
              <CardContent className="space-y-3 text-sm">
                <p>{run.final_report.summary}</p>
                <p><strong>Status:</strong> {run.final_report.final_status}</p>
                <p><strong>Timeline:</strong> {run.final_report.timeline_summary}</p>
                <p><strong>Memory:</strong> {run.final_report.memory_summary}</p>
                {run.final_report.key_learnings.length > 0 && (
                  <div>
                    <strong>Key Learnings:</strong>
                    <ul className="ml-4 list-disc">{run.final_report.key_learnings.map((l, i) => <li key={i}>{l}</li>)}</ul>
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </div>

        <div className="space-y-4">
          <WorkflowControls runId={run.id} status={run.status} />
          <EventInjector runId={run.id} />
          <InstructionPanel runId={run.id} />
        </div>
      </div>
    </div>
  );
}
