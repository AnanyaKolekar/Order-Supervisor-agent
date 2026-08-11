import pytest

from app.agents.wake_classifier import WakeClassifier
from app.agents.planner import Planner
from app.agents.types import AgentContext


@pytest.fixture
def context():
    return AgentContext(
        run_id="test-run",
        supervisor_name="Test",
        base_prompt="Test prompt",
        order={"external_id": "ORD-1", "customer_name": "Test", "order_status": "created"},
        available_tools=["create_internal_note", "escalate_issue", "close_workflow"],
    )


def test_wake_classifier_important_event():
    classifier = WakeClassifier()
    result = classifier.classify("payment_failed", {}, "balanced")
    assert result.should_wake is True


def test_wake_classifier_conservative_moderate():
    classifier = WakeClassifier()
    result = classifier.classify("payment_confirmed", {}, "conservative")
    assert result.should_wake is False


def test_planner_payment_failed(context):
    planner = Planner()
    decision = planner.plan(context, "signal_received", "payment_failed")
    tool_names = [t["name"] for t in decision.tools_to_execute]
    assert "escalate_issue" in tool_names


def test_planner_delivered_closes(context):
    planner = Planner()
    decision = planner.plan(context, "signal_received", "delivered")
    assert decision.should_close is True
