from datetime import datetime, timezone

from app.agents.types import AgentContext


class TimelineManager:
    """Records workflow timeline entries."""

    def record(
        self,
        context: AgentContext,
        event: str,
        source: str,
        decision: str | None = None,
        tool_executed: str | None = None,
        notes: str | None = None,
    ) -> dict:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "source": source,
            "decision": decision,
            "tool_executed": tool_executed,
            "notes": notes,
        }
        context.timeline.append(entry)
        return entry

    def summarize(self, context: AgentContext) -> str:
        if not context.timeline:
            return "No timeline events recorded."
        recent = context.timeline[-10:]
        parts = [f"{e['event']} ({e['source']})" for e in recent]
        return " -> ".join(parts)
