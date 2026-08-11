import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { TimelineEntry } from "@/types";
import { format } from "date-fns";

export function TimelineCard({ entry }: { entry: TimelineEntry }) {
  return (
    <Card>
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm font-medium">{entry.event}</CardTitle>
          <span className="text-xs text-slate-400">
            {format(new Date(entry.timestamp), "MMM d, HH:mm:ss")}
          </span>
        </div>
      </CardHeader>
      <CardContent className="space-y-1 text-sm">
        <p><span className="text-slate-500">Source:</span> {entry.source}</p>
        {entry.decision && <p><span className="text-slate-500">Decision:</span> {entry.decision}</p>}
        {entry.tool_executed && (
          <p><span className="text-slate-500">Tool:</span> {entry.tool_executed}</p>
        )}
        {entry.notes && <p className="text-slate-600">{entry.notes}</p>}
      </CardContent>
    </Card>
  );
}
