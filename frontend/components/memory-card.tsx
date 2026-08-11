import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { MemoryEntry } from "@/types";
import { format } from "date-fns";

export function MemoryCard({ entry }: { entry: MemoryEntry }) {
  return (
    <Card>
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm capitalize">{entry.memory_type.replace("_", " ")}</CardTitle>
          <span className="text-xs text-slate-400">
            {format(new Date(entry.created_at), "MMM d, HH:mm")}
          </span>
        </div>
      </CardHeader>
      <CardContent>
        <p className="text-sm text-slate-700 dark:text-slate-300">{entry.content}</p>
      </CardContent>
    </Card>
  );
}
