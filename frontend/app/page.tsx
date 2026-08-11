"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/services/api";
import { MetricCard } from "@/components/metric-card";
import { OrderCard } from "@/components/order-card";

export default function DashboardPage() {
  const { data: metrics, isLoading: metricsLoading } = useQuery({
    queryKey: ["metrics"],
    queryFn: api.getMetrics,
  });

  const { data: runs, isLoading: runsLoading } = useQuery({
    queryKey: ["runs"],
    queryFn: () => api.listRuns(),
  });

  const activeRuns = runs?.filter((r) => !["completed", "terminated", "failed"].includes(r.status)) || [];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <p className="text-slate-500">Order Supervisor AI — real-time workflow monitoring</p>
      </div>

      {metricsLoading ? (
        <p className="text-slate-400">Loading metrics...</p>
      ) : metrics ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <MetricCard title="Running Orders" value={metrics.running_orders} />
          <MetricCard title="Sleeping Workflows" value={metrics.sleeping_workflows} />
          <MetricCard title="Completed Orders" value={metrics.completed_orders} />
          <MetricCard
            title="Avg Duration"
            value={`${Math.round(metrics.average_workflow_duration_seconds)}s`}
          />
          <MetricCard title="Tool Calls" value={metrics.tool_calls} />
          <MetricCard title="Escalations" value={metrics.escalations} />
          <MetricCard title="Wake Count" value={metrics.wake_count} />
          <MetricCard title="Memory Updates" value={metrics.memory_updates} />
        </div>
      ) : null}

      <div>
        <h2 className="mb-4 text-xl font-semibold">Active Runs</h2>
        {runsLoading ? (
          <p className="text-slate-400">Loading runs...</p>
        ) : activeRuns.length === 0 ? (
          <p className="text-slate-400">No active runs. Start one from Supervisors.</p>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {activeRuns.slice(0, 6).map((run) => (
              <OrderCard key={run.id} run={run} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
