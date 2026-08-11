"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { api } from "@/services/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAppStore } from "@/store/useAppStore";
import { Plus, Trash2, Edit } from "lucide-react";

export default function SupervisorsPage() {
  const queryClient = useQueryClient();
  const { showToast } = useAppStore();

  const { data: supervisors, isLoading } = useQuery({
    queryKey: ["supervisors"],
    queryFn: api.listSupervisors,
  });

  const deleteMutation = useMutation({
    mutationFn: api.deleteSupervisor,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["supervisors"] });
      showToast("Supervisor deleted", "success");
    },
    onError: (e) => showToast(e.message, "error"),
  });

  const startRunMutation = useMutation({
    mutationFn: (supervisorId: string) =>
      api.createRun({
        supervisor_id: supervisorId,
        order: {
          external_id: `ORD-${Date.now()}`,
          customer_name: "Demo Customer",
          customer_email: "demo@example.com",
          order_total: 99.99,
          order_status: "created",
        },
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["runs"] });
      showToast("Order run started", "success");
    },
    onError: (e) => showToast(e.message, "error"),
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Supervisor Templates</h1>
          <p className="text-slate-500">Manage AI supervisor configurations</p>
        </div>
        <Link href="/supervisors/create">
          <Button><Plus className="mr-1 h-4 w-4" /> Create Supervisor</Button>
        </Link>
      </div>

      {isLoading ? (
        <p className="text-slate-400">Loading...</p>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {supervisors?.map((s) => (
            <Card key={s.id}>
              <CardHeader className="flex flex-row items-start justify-between">
                <div>
                  <CardTitle>{s.name}</CardTitle>
                  <p className="text-sm text-slate-500">{s.description}</p>
                </div>
                <span className="rounded-full bg-blue-100 px-2 py-0.5 text-xs capitalize text-blue-700">
                  {s.default_wake_policy}
                </span>
              </CardHeader>
              <CardContent className="space-y-3">
                <p className="text-sm text-slate-600 line-clamp-2">{s.base_prompt}</p>
                <div className="flex flex-wrap gap-2 text-xs text-slate-400">
                  <span>Model: {s.llm_model}</span>
                  <span>Temp: {s.temperature}</span>
                  <span>Aggressiveness: {s.aggressiveness}</span>
                </div>
                <div className="flex gap-2">
                  <Button size="sm" onClick={() => startRunMutation.mutate(s.id)}>
                    Start Order
                  </Button>
                  <Link href={`/supervisors/${s.id}/edit`}>
                    <Button size="sm" variant="outline"><Edit className="h-3 w-3" /></Button>
                  </Link>
                  <Button
                    size="sm"
                    variant="destructive"
                    onClick={() => {
                      if (confirm("Delete this supervisor?")) deleteMutation.mutate(s.id);
                    }}
                  >
                    <Trash2 className="h-3 w-3" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
