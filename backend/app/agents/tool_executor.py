from typing import Any


class ToolExecutor:
    """Executes mocked supervisor tools."""

    async def execute(self, tool_name: str, tool_input: dict[str, Any]) -> dict[str, Any]:
        executors = {
            "send_customer_message": self._send_customer_message,
            "create_internal_note": self._create_internal_note,
            "escalate_issue": self._escalate_issue,
            "mark_order_for_review": self._mark_order_for_review,
            "schedule_wake_up": self._schedule_wake_up,
            "close_workflow": self._close_workflow,
        }
        handler = executors.get(tool_name)
        if not handler:
            return {"success": False, "error": f"Unknown tool: {tool_name}"}
        return await handler(tool_input)

    async def _send_customer_message(self, input_data: dict) -> dict:
        message = input_data.get("message", "")
        return {
            "success": True,
            "tool": "send_customer_message",
            "result": {"sent": True, "message": message, "channel": "email"},
        }

    async def _create_internal_note(self, input_data: dict) -> dict:
        note = input_data.get("note", "")
        return {
            "success": True,
            "tool": "create_internal_note",
            "result": {"created": True, "note": note},
        }

    async def _escalate_issue(self, input_data: dict) -> dict:
        return {
            "success": True,
            "tool": "escalate_issue",
            "result": {
                "escalated": True,
                "reason": input_data.get("reason", ""),
                "priority": input_data.get("priority", "medium"),
                "ticket_id": "ESC-1001",
            },
        }

    async def _mark_order_for_review(self, input_data: dict) -> dict:
        return {
            "success": True,
            "tool": "mark_order_for_review",
            "result": {
                "marked": True,
                "reason": input_data.get("reason", ""),
            },
        }

    async def _schedule_wake_up(self, input_data: dict) -> dict:
        hours = input_data.get("hours", 4)
        return {
            "success": True,
            "tool": "schedule_wake_up",
            "result": {"scheduled": True, "hours": hours},
        }

    async def _close_workflow(self, input_data: dict) -> dict:
        return {
            "success": True,
            "tool": "close_workflow",
            "result": {
                "closed": True,
                "reason": input_data.get("reason", "Workflow completed"),
            },
        }
