from app.agents.types import AgentContext, WakeClassification
from app.schemas import EventType

IMPORTANT_EVENTS = {
    EventType.PAYMENT_FAILED,
    EventType.SHIPMENT_DELAYED,
    EventType.REFUND_REQUESTED,
    EventType.CUSTOMER_MESSAGE_RECEIVED,
    EventType.NO_UPDATE_FOR_N_HOURS,
}

MODERATE_EVENTS = {
    EventType.PAYMENT_CONFIRMED,
    EventType.SHIPMENT_CREATED,
    EventType.DELIVERED,
}


class WakeClassifier:
    """Determines whether an incoming event should wake the workflow."""

    def classify(self, event_type: str, payload: dict | None, wake_policy: str) -> WakeClassification:
        try:
            event = EventType(event_type)
        except ValueError:
            event = EventType.UNKNOWN_EVENT

        if event in IMPORTANT_EVENTS:
            return WakeClassification(
                should_wake=True,
                reason=f"Important event: {event.value}",
                confidence=0.95,
            )

        if event in MODERATE_EVENTS:
            if wake_policy == "aggressive":
                return WakeClassification(
                    should_wake=True,
                    reason=f"Moderate event with aggressive wake policy: {event.value}",
                    confidence=0.8,
                )
            if wake_policy == "conservative":
                return WakeClassification(
                    should_wake=False,
                    reason=f"Moderate event suppressed by conservative policy: {event.value}",
                    confidence=0.7,
                )
            return WakeClassification(
                should_wake=True,
                reason=f"Moderate event with balanced policy: {event.value}",
                confidence=0.75,
            )

        if event == EventType.ORDER_CREATED:
            return WakeClassification(
                should_wake=True,
                reason="Order created - initial wake",
                confidence=1.0,
            )

        return WakeClassification(
            should_wake=False,
            reason=f"Event stored without wake: {event.value}",
            confidence=0.6,
        )
