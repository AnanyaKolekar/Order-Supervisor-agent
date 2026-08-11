from dataclasses import asdict
from typing import Any

from temporalio import activity

from app.agents.runtime import AgentRuntime
from app.agents.types import AgentContext
from app.core.logging import get_logger

logger = get_logger(__name__)
runtime = AgentRuntime()


def _build_context(run_id: str, supervisor_config: dict, order_data: dict, context_state: dict | None) -> AgentContext:
    state = context_state or {}
    return AgentContext(
        run_id=run_id,
        supervisor_name=supervisor_config.get("name", ""),
        base_prompt=supervisor_config.get("base_prompt", ""),
        order=order_data,
        working_memory=state.get("working_memory", []),
        rolling_summary=state.get("rolling_summary", ""),
        pending_tasks=state.get("pending_tasks", []),
        user_instructions=state.get("user_instructions", []),
        timeline=state.get("timeline", []),
        available_tools=supervisor_config.get("available_tools", []),
        wake_policy=supervisor_config.get("default_wake_policy", "balanced"),
        aggressiveness=supervisor_config.get("aggressiveness", 5),
        model_name=supervisor_config.get("llm_model", "llama-3.3-70b-versatile"),
        temperature=supervisor_config.get("temperature", 0.3),
    )


@activity.defn(name="run_ai_inference")
async def run_ai_inference(
    run_id: str,
    supervisor_config: dict,
    order_data: dict,
    context_state: dict,
    trigger: str,
    event_type: str | None = None,
    event_payload: dict | None = None,
) -> dict[str, Any]:
    logger.info("activity_ai_inference", run_id=run_id, trigger=trigger)
    context = _build_context(run_id, supervisor_config, order_data, context_state)
    result = await runtime.run_inference(context, trigger, event_type, event_payload)

    return {
        "context_state": {
            "working_memory": context.working_memory,
            "rolling_summary": context.rolling_summary,
            "pending_tasks": context.pending_tasks,
            "user_instructions": context.user_instructions,
            "timeline": context.timeline,
        },
        "tool_results": result["tool_results"],
        "next_wake_hours": result["next_wake_hours"],
        "should_close": result["decision"].should_close,
        "memory_snapshot": result["memory_snapshot"],
    }


@activity.defn(name="execute_tool")
async def execute_tool(tool_name: str, tool_input: dict) -> dict:
    logger.info("activity_tool_execution", tool=tool_name)
    return await runtime.tool_executor.execute(tool_name, tool_input)


@activity.defn(name="generate_final_report")
async def generate_final_report(
    run_id: str,
    supervisor_config: dict,
    order_data: dict,
    context_state: dict,
    final_status: str,
) -> dict:
    logger.info("activity_final_report", run_id=run_id)
    context = _build_context(run_id, supervisor_config, order_data, context_state)
    return runtime.generate_final_report(context, final_status)


@activity.defn(name="persist_workflow_state")
async def persist_workflow_state(
    run_id: str,
    context_state: dict,
    tool_results: list[dict],
    status: str | None = None,
    final_report: dict | None = None,
) -> None:
    from app.database.session import async_session_factory
    from app.services import RunService

    logger.info("activity_persist_state", run_id=run_id, status=status)
    async with async_session_factory() as session:
        service = RunService(session)
        await service.persist_workflow_state(
            run_id=run_id,
            context_data={"memory_snapshot": context_state},
            tool_results=tool_results,
            final_report=final_report,
            status=status,
        )
        await session.commit()
