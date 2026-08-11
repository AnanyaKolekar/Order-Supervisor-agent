"use client";

import { use } from "react";
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { SupervisorForm } from "@/components/supervisor-form";
import { api } from "@/services/api";
import { useAppStore } from "@/store/useAppStore";

export default function EditSupervisorPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const { showToast } = useAppStore();

  const { data: supervisor, isLoading } = useQuery({
    queryKey: ["supervisor", id],
    queryFn: () => api.getSupervisor(id),
  });

  if (isLoading) return <p>Loading...</p>;
  if (!supervisor) return <p>Not found</p>;

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-3xl font-bold">Edit Supervisor</h1>
      <SupervisorForm
        initial={supervisor}
        submitLabel="Update Supervisor"
        onSubmit={async (data) => {
          await api.updateSupervisor(id, data);
          showToast("Supervisor updated", "success");
          router.push("/supervisors");
        }}
      />
    </div>
  );
}
