"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/services/api";
import { useAppStore } from "@/store/useAppStore";

const PRESETS = [
  "Prioritize speed over cost",
  "Avoid contacting customer",
  "Escalate immediately",
];

export function InstructionPanel({ runId }: { runId: string }) {
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(false);
  const { showToast } = useAppStore();

  const handleInject = async () => {
    if (!content.trim()) return;
    setLoading(true);
    try {
      await api.injectInstruction(runId, content);
      showToast("Instruction injected", "success");
      setContent("");
    } catch (e) {
      showToast(e instanceof Error ? e.message : "Failed", "error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Inject Instructions</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <Textarea
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Enter instruction for the AI supervisor..."
          rows={3}
        />
        <div className="flex flex-wrap gap-2">
          {PRESETS.map((preset) => (
            <button
              key={preset}
              onClick={() => setContent(preset)}
              className="rounded-full bg-slate-100 px-3 py-1 text-xs hover:bg-slate-200 dark:bg-slate-800"
            >
              {preset}
            </button>
          ))}
        </div>
        <Button onClick={handleInject} disabled={loading || !content.trim()} className="w-full">
          {loading ? "Injecting..." : "Inject Instruction"}
        </Button>
      </CardContent>
    </Card>
  );
}
