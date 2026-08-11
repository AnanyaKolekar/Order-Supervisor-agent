import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import Link from "next/link";
import type { WorkflowRun } from "@/types";
import { formatDistanceToNow } from "date-fns";

export function OrderCard({ run }: { run: WorkflowRun }) {
  return (
    <Link href={`/runs/${run.id}`}>
      <Card className="transition-shadow hover:shadow-md">
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle className="text-base">
            {run.order?.external_id || run.temporal_workflow_id}
          </CardTitle>
          <Badge status={run.status} />
        </CardHeader>
        <CardContent>
          <p className="text-sm text-slate-500">
            {run.order?.customer_name || "Unknown customer"}
          </p>
          <div className="mt-3 flex gap-4 text-xs text-slate-400">
            <span>Wakes: {run.wake_count}</span>
            <span>Tools: {run.tool_call_count}</span>
            <span>Escalations: {run.escalation_count}</span>
          </div>
          {run.started_at && (
            <p className="mt-2 text-xs text-slate-400">
              Started {formatDistanceToNow(new Date(run.started_at), { addSuffix: true })}
            </p>
          )}
        </CardContent>
      </Card>
    </Link>
  );
}
