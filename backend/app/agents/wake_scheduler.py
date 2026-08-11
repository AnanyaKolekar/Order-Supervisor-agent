from app.agents.types import AgentContext


class WakeScheduler:
    """Computes next wake intervals based on policy and context."""

    POLICY_HOURS = {
        "aggressive": 1.0,
        "balanced": 4.0,
        "conservative": 8.0,
    }

    def compute_next_wake(
        self,
        context: AgentContext,
        explicit_hours: float | None = None,
    ) -> float:
        if explicit_hours is not None:
            return max(0.5, explicit_hours)

        base = self.POLICY_HOURS.get(context.wake_policy, 4.0)
        adjustment = max(0, 10 - context.aggressiveness) * 0.25
        return base + adjustment
