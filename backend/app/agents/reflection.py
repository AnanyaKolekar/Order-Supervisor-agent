from app.agents.types import AgentContext


class ReflectionEngine:
    """Generates final reports and key learnings from workflow context."""

    def generate_report(self, context: AgentContext, final_status: str) -> dict:
        actions = [
            entry.get("tool_executed")
            for entry in context.timeline
            if entry.get("tool_executed")
        ]
        unique_actions = list(dict.fromkeys(actions))

        learnings = []
        if any("escalate" in a for a in unique_actions if a):
            learnings.append("Escalation was required during this order lifecycle")
        if any("delay" in m.lower() for m in context.working_memory):
            learnings.append("Shipment delays were encountered")
        if final_status == "completed":
            learnings.append("Order completed successfully with automated supervision")
        if not learnings:
            learnings.append("Standard order supervision completed without major incidents")

        recommendations = []
        if context.pending_tasks:
            recommendations.append(f"Resolve pending tasks: {'; '.join(context.pending_tasks)}")
        if final_status != "completed":
            recommendations.append("Continue monitoring until terminal state reached")
        recommendations.append("Review timeline for optimization opportunities")

        return {
            "summary": (
                f"Supervised order {context.order.get('external_id')} "
                f"for customer {context.order.get('customer_name')}. "
                f"Final status: {final_status}. "
                f"Executed {len(unique_actions)} unique tool actions."
            ),
            "actions_taken": unique_actions,
            "timeline_summary": self._timeline_summary(context),
            "memory_summary": self._memory_summary(context),
            "key_learnings": learnings,
            "recommendations": recommendations,
            "final_status": final_status,
        }

    def _timeline_summary(self, context: AgentContext) -> str:
        if not context.timeline:
            return "No events in timeline."
        events = [e["event"] for e in context.timeline]
        return f"Processed {len(events)} events: {', '.join(events[-8:])}"

    def _memory_summary(self, context: AgentContext) -> str:
        parts = []
        if context.rolling_summary:
            parts.append(context.rolling_summary)
        if context.working_memory:
            parts.append("Recent: " + "; ".join(context.working_memory[-3:]))
        return " | ".join(parts) if parts else "Minimal memory footprint."
