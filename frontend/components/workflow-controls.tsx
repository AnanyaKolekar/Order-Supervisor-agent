"use client";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/services/api";
import { useAppStore } from "@/store/useAppStore";
import type { RunStatus } from "@/types";
import { Pause, Play, Square } from "lucide-react";
import { useState } from "react";

export function WorkflowControls({ runId, status }: { runId: string; status: RunStatus }) {
  const [loading, setLoading] = useState<string | null>(null);
  const { showToast } = useAppStore();

  const handleAction = async (action: "pause" | "resume" | "terminate") => {
    if (action === "terminate" && !confirm("Are you sure you want to terminate this workflow?")) return;
    setLoading(action);
    try {
      if (action === "pause") await api.pauseRun(runId);
      else if (action === "resume") await api.resumeRun(runId);
      else await api.terminateRun(runId);
      showToast(`Workflow ${action}d`, "success");
    } catch (e) {
      showToast(e instanceof Error ? e.message : "Action failed", "error");
    } finally {
      setLoading(null);
    }
  };

  const isTerminal = status === "completed" || status === "terminated" || status === "failed";

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Workflow Controls</CardTitle>
      </CardHeader>
      <CardContent className="flex gap-2">
        {!isTerminal && status !== "paused" && (
          <Button variant="outline" onClick={() => handleAction("pause")} disabled={!!loading}>
            <Pause className="mr-1 h-4 w-4" />
            {loading === "pause" ? "..." : "Pause"}
          </Button>
        )}
        {!isTerminal && status === "paused" && (
          <Button onClick={() => handleAction("resume")} disabled={!!loading}>
            <Play className="mr-1 h-4 w-4" />
            {loading === "resume" ? "..." : "Resume"}
          </Button>
        )}
        {!isTerminal && (
          <Button variant="destructive" onClick={() => handleAction("terminate")} disabled={!!loading}>
            <Square className="mr-1 h-4 w-4" />
            {loading === "terminate" ? "..." : "Terminate"}
          </Button>
        )}
        {isTerminal && <p className="text-sm text-slate-500">Workflow has ended.</p>}
      </CardContent>
    </Card>
  );
}
