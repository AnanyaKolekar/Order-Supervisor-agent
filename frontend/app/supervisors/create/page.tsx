"use client";

import { useRouter } from "next/navigation";
import { SupervisorForm } from "@/components/supervisor-form";
import { api } from "@/services/api";
import { useAppStore } from "@/store/useAppStore";

export default function CreateSupervisorPage() {
  const router = useRouter();
  const { showToast } = useAppStore();

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-3xl font-bold">Create Supervisor</h1>
      <SupervisorForm
        onSubmit={async (data) => {
          await api.createSupervisor(data);
          showToast("Supervisor created", "success");
          router.push("/supervisors");
        }}
      />
    </div>
  );
}
