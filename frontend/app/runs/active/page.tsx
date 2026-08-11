"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/services/api";
import { OrderCard } from "@/components/order-card";

export default function ActiveRunsPage() {
  const { data: runs, isLoading } = useQuery({
    queryKey: ["runs", "active"],
    queryFn: () => api.listRuns(),
  });

  const active = runs?.filter((r) => !["completed", "terminated", "failed"].includes(r.status)) || [];

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Active Runs</h1>
      {isLoading ? (
        <p className="text-slate-400">Loading...</p>
      ) : active.length === 0 ? (
        <p className="text-slate-400">No active runs.</p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {active.map((run) => <OrderCard key={run.id} run={run} />)}
        </div>
      )}
    </div>
  );
}
