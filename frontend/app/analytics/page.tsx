"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/services/api";
import { MetricCard } from "@/components/metric-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

export default function AnalyticsPage() {
  const { data: metrics } = useQuery({ queryKey: ["metrics"], queryFn: api.getMetrics });
  const { data: runs } = useQuery({ queryKey: ["runs"], queryFn: () => api.listRuns() });

  const chartData = runs?.slice(0, 10).map((r) => ({
    name: r.order?.external_id?.slice(-6) || r.id.slice(0, 6),
    wakes: r.wake_count,
    tools: r.tool_call_count,
    escalations: r.escalation_count,
  })) || [];

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Analytics</h1>

      {metrics && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <MetricCard title="Total Tool Calls" value={metrics.tool_calls} />
          <MetricCard title="Total Escalations" value={metrics.escalations} />
          <MetricCard title="Total Wakes" value={metrics.wake_count} />
          <MetricCard title="Memory Updates" value={metrics.memory_updates} />
        </div>
      )}

      <Card>
        <CardHeader><CardTitle>Run Activity</CardTitle></CardHeader>
        <CardContent>
          {chartData.length === 0 ? (
            <p className="text-slate-400">No data yet. Start some runs to see analytics.</p>
          ) : (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="wakes" fill="#3b82f6" name="Wakes" />
                <Bar dataKey="tools" fill="#10b981" name="Tools" />
                <Bar dataKey="escalations" fill="#ef4444" name="Escalations" />
              </BarChart>
            </ResponsiveContainer>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
