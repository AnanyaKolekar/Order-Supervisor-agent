from app.agents.types import AgentContext, AgentDecision


class Planner:
    """Plans agent actions based on context and trigger."""

    def plan(
        self,
        context: AgentContext,
        trigger: str,
        event_type: str | None = None,
        event_payload: dict | None = None,
    ) -> AgentDecision:
        order_status = context.order.get("order_status", "created")
        reasoning_parts = [
            f"Trigger: {trigger}",
            f"Order status: {order_status}",
            f"Wake policy: {context.wake_policy}",
        ]
        if event_type:
            reasoning_parts.append(f"Event: {event_type}")

        tools: list[dict] = []
        memory_updates: list[dict[str, str]] = []
        should_close = False
        next_wake_hours: float | None = None

        if trigger == "workflow_start" or event_type == "order_created":
            tools.append({
                "name": "create_internal_note",
                "input": {"note": f"Started supervising order {context.order.get('external_id')}"},
            })
            memory_updates.append({
                "type": "observation",
                "content": f"Order supervision initiated for {context.order.get('external_id')}",
            })
            next_wake_hours = 2.0

        elif event_type == "payment_failed":
            tools.append({
                "name": "send_customer_message",
                "input": {"message": "We noticed a payment issue. Please update your payment method."},
            })
            tools.append({
                "name": "escalate_issue",
                "input": {"reason": "Payment failed", "priority": "high"},
            })
            memory_updates.append({"type": "action", "content": "Payment failure detected and escalated"})
            next_wake_hours = 1.0

        elif event_type == "payment_confirmed":
            tools.append({
                "name": "create_internal_note",
                "input": {"note": "Payment confirmed, monitoring shipment"},
            })
            memory_updates.append({"type": "observation", "content": "Payment confirmed successfully"})
            next_wake_hours = 4.0

        elif event_type == "shipment_delayed":
            tools.append({
                "name": "send_customer_message",
                "input": {"message": "Your shipment is delayed. We are actively monitoring the situation."},
            })
            tools.append({
                "name": "mark_order_for_review",
                "input": {"reason": "Shipment delay detected"},
            })
            memory_updates.append({"type": "action", "content": "Shipment delay handled with customer notification"})
            next_wake_hours = 2.0

        elif event_type == "delivered":
            tools.append({
                "name": "send_customer_message",
                "input": {"message": "Your order has been delivered. Thank you for shopping with us!"},
            })
            tools.append({"name": "close_workflow", "input": {"reason": "Order delivered successfully"}})
            memory_updates.append({"type": "observation", "content": "Order delivered, closing workflow"})
            should_close = True

        elif event_type == "refund_requested":
            tools.append({
                "name": "escalate_issue",
                "input": {"reason": "Customer requested refund", "priority": "high"},
            })
            tools.append({
                "name": "mark_order_for_review",
                "input": {"reason": "Refund request pending review"},
            })
            memory_updates.append({"type": "action", "content": "Refund request escalated for review"})
            next_wake_hours = 1.0

        elif event_type == "customer_message_received":
            message = (event_payload or {}).get("message", "Customer inquiry received")
            tools.append({
                "name": "create_internal_note",
                "input": {"note": f"Customer message: {message}"},
            })
            if "urgent" in message.lower() or "refund" in message.lower():
                tools.append({
                    "name": "escalate_issue",
                    "input": {"reason": f"Urgent customer message: {message[:100]}", "priority": "high"},
                })
            memory_updates.append({"type": "observation", "content": f"Customer message processed: {message[:80]}"})
            next_wake_hours = 2.0

        elif event_type == "no_update_for_n_hours":
            hours = (event_payload or {}).get("hours", 24)
            tools.append({
                "name": "create_internal_note",
                "input": {"note": f"No updates for {hours} hours, performing check-in"},
            })
            memory_updates.append({"type": "observation", "content": f"Scheduled wake after {hours}h inactivity"})
            next_wake_hours = 4.0

        elif trigger == "timer_expired":
            tools.append({
                "name": "create_internal_note",
                "input": {"note": "Scheduled wake-up check performed"},
            })
            memory_updates.append({"type": "observation", "content": "Periodic check completed"})
            next_wake_hours = 4.0

        else:
            tools.append({
                "name": "create_internal_note",
                "input": {"note": f"Processed event: {event_type or trigger}"},
            })
            memory_updates.append({
                "type": "observation",
                "content": f"Handled {event_type or trigger}",
            })
            next_wake_hours = 4.0

        if context.user_instructions:
            instruction_text = "; ".join(context.user_instructions[-3:])
            reasoning_parts.append(f"User instructions: {instruction_text}")
            if any("escalate" in i.lower() for i in context.user_instructions):
                if not any(t["name"] == "escalate_issue" for t in tools):
                    tools.append({
                        "name": "escalate_issue",
                        "input": {"reason": "User instruction: escalate immediately", "priority": "high"},
                    })
            if any("avoid contacting" in i.lower() for i in context.user_instructions):
                tools = [t for t in tools if t["name"] != "send_customer_message"]

        available = set(context.available_tools)
        tools = [t for t in tools if t["name"] in available]

        return AgentDecision(
            reasoning=" | ".join(reasoning_parts),
            tools_to_execute=tools,
            memory_updates=memory_updates,
            next_wake_hours=next_wake_hours,
            should_close=should_close,
            timeline_notes=f"Planned {len(tools)} tool(s) for {trigger}",
        )
