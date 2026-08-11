import json
from typing import Any

from app.agents.planner import Planner
from app.agents.memory_manager import MemoryManager
from app.agents.timeline_manager import TimelineManager
from app.agents.tool_executor import ToolExecutor
from app.agents.wake_scheduler import WakeScheduler
from app.agents.wake_classifier import WakeClassifier
from app.agents.reflection import ReflectionEngine
from app.agents.types import AgentContext, AgentDecision
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class LLMClient:
    """Groq LLM client with fallback to rule-based planning."""

    async def enhance_decision(
        self,
        context: AgentContext,
        base_decision: AgentDecision,
    ) -> AgentDecision:
        if not settings.groq_api_key:
            return base_decision

        try:
            from langchain_core.messages import HumanMessage, SystemMessage
            from langchain_groq import ChatGroq

            llm = ChatGroq(
                model_name=context.model_name or settings.model_name,
                temperature=context.temperature,
                api_key=settings.groq_api_key,
            )

            prompt = self._build_prompt(context, base_decision)
            response = await llm.ainvoke([
                SystemMessage(content=context.base_prompt),
                HumanMessage(content=prompt),
            ])

            enhanced = self._parse_llm_response(response.content, base_decision)
            logger.info("llm_enhancement_applied", run_id=context.run_id)
            return enhanced
        except Exception as exc:
            logger.warning("llm_enhancement_failed", error=str(exc), run_id=context.run_id)
            return base_decision

    def _build_prompt(self, context: AgentContext, decision: AgentDecision) -> str:
        return json.dumps({
            "order": context.order,
            "working_memory": context.working_memory[-5:],
            "rolling_summary": context.rolling_summary,
            "user_instructions": context.user_instructions,
            "base_decision": {
                "reasoning": decision.reasoning,
                "tools": decision.tools_to_execute,
                "should_close": decision.should_close,
            },
            "instruction": "Review the base decision and return JSON with keys: reasoning, should_close, additional_notes",
        })

    def _parse_llm_response(self, content: str, base_decision: AgentDecision) -> AgentDecision:
        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            data = json.loads(content.strip())
            reasoning = data.get("reasoning", base_decision.reasoning)
            should_close = data.get("should_close", base_decision.should_close)
            notes = data.get("additional_notes", "")
            return AgentDecision(
                reasoning=f"{reasoning} | LLM: {notes}" if notes else reasoning,
                tools_to_execute=base_decision.tools_to_execute,
                memory_updates=base_decision.memory_updates,
                next_wake_hours=base_decision.next_wake_hours,
                should_close=should_close,
                timeline_notes=base_decision.timeline_notes,
            )
        except (json.JSONDecodeError, IndexError):
            return base_decision


class AgentRuntime:
    """Composed agent runtime orchestrating all sub-components."""

    def __init__(self) -> None:
        self.planner = Planner()
        self.memory_manager = MemoryManager()
        self.timeline_manager = TimelineManager()
        self.tool_executor = ToolExecutor()
        self.wake_scheduler = WakeScheduler()
        self.wake_classifier = WakeClassifier()
        self.reflection_engine = ReflectionEngine()
        self.llm_client = LLMClient()

    async def run_inference(
        self,
        context: AgentContext,
        trigger: str,
        event_type: str | None = None,
        event_payload: dict | None = None,
    ) -> dict[str, Any]:
        logger.info(
            "ai_inference_start",
            run_id=context.run_id,
            trigger=trigger,
            event_type=event_type,
        )

        decision = self.planner.plan(context, trigger, event_type, event_payload)
        decision = await self.llm_client.enhance_decision(context, decision)

        tool_results = []
        for tool_spec in decision.tools_to_execute:
            result = await self.tool_executor.execute(tool_spec["name"], tool_spec.get("input", {}))
            tool_results.append(result)
            self.timeline_manager.record(
                context,
                event=event_type or trigger,
                source="agent",
                decision=decision.reasoning[:200],
                tool_executed=tool_spec["name"],
                notes=str(result.get("result", ""))[:200],
            )

        self.memory_manager.apply_updates(context, decision.memory_updates)

        next_wake_hours = self.wake_scheduler.compute_next_wake(context, decision.next_wake_hours)

        if any(t["name"] == "close_workflow" for t in decision.tools_to_execute):
            decision.should_close = True

        self.timeline_manager.record(
            context,
            event="inference_complete",
            source="runtime",
            decision=decision.reasoning[:200],
            notes=decision.timeline_notes,
        )

        logger.info(
            "ai_inference_complete",
            run_id=context.run_id,
            tools_executed=len(tool_results),
            should_close=decision.should_close,
        )

        return {
            "decision": decision,
            "tool_results": tool_results,
            "next_wake_hours": next_wake_hours,
            "memory_snapshot": self.memory_manager.get_memory_snapshot(context),
        }

    def classify_wake(self, event_type: str, payload: dict | None, wake_policy: str):
        return self.wake_classifier.classify(event_type, payload, wake_policy)

    def generate_final_report(self, context: AgentContext, final_status: str) -> dict:
        return self.reflection_engine.generate_report(context, final_status)
