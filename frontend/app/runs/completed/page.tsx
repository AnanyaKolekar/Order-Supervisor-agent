"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/services/api";
import { OrderCard } from "@/components/order-card";

export default function CompletedRunsPage() {
  const { data: runs, isLoading } = useQuery({
    queryKey: ["runs", "completed"],
    queryFn: () => api.listRuns("completed"),
  });

  const completed = runs?.filter((r) => ["completed", "terminated"].includes(r.status)) || [];

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Completed Runs</h1>
      {isLoading ? (
        <p className="text-slate-400">Loading...</p>
      ) : completed.length === 0 ? (
        <p className="text-slate-400">No completed runs yet.</p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {completed.map((run) => <OrderCard key={run.id} run={run} />)}
        </div>
      )}
    </div>
  );
}
