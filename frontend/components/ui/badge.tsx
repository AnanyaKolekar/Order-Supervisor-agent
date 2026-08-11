import { cn } from "@/lib/utils";
import type { RunStatus } from "@/types";

const statusColors: Record<RunStatus, string> = {
  pending: "bg-yellow-100 text-yellow-800",
  running: "bg-green-100 text-green-800",
  sleeping: "bg-blue-100 text-blue-800",
  paused: "bg-orange-100 text-orange-800",
  completed: "bg-slate-100 text-slate-800",
  terminated: "bg-red-100 text-red-800",
  failed: "bg-red-100 text-red-800",
};

export function Badge({ status, className }: { status: RunStatus; className?: string }) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium capitalize",
        statusColors[status],
        className
      )}
    >
      {status}
    </span>
  );
}
