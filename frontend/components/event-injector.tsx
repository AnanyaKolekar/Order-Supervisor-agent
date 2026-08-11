"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Select } from "@/components/ui/input";
import { Label } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EVENT_TYPES, type EventType } from "@/types";
import { api } from "@/services/api";
import { useAppStore } from "@/store/useAppStore";

export function EventInjector({ runId }: { runId: string }) {
  const [eventType, setEventType] = useState<EventType>("payment_confirmed");
  const [loading, setLoading] = useState(false);
  const { showToast } = useAppStore();

  const handleSend = async () => {
    setLoading(true);
    try {
      const result = await api.sendEvent(runId, eventType, undefined, crypto.randomUUID());
      showToast(
        result.woke_workflow ? `Event sent — workflow woken` : `Event stored — workflow sleeping`,
        "success"
      );
    } catch (e) {
      showToast(e instanceof Error ? e.message : "Failed to send event", "error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Inject Event</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <div>
          <Label>Event Type</Label>
          <Select value={eventType} onChange={(e) => setEventType(e.target.value as EventType)}>
            {EVENT_TYPES.map((t) => (
              <option key={t} value={t}>{t.replace(/_/g, " ")}</option>
            ))}
          </Select>
        </div>
        <Button onClick={handleSend} disabled={loading} className="w-full">
          {loading ? "Sending..." : "Send Event"}
        </Button>
      </CardContent>
    </Card>
  );
}
