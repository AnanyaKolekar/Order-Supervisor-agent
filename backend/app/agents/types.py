from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class AgentContext:
    run_id: str
    supervisor_name: str
    base_prompt: str
    order: dict[str, Any]
    working_memory: list[str] = field(default_factory=list)
    rolling_summary: str = ""
    pending_tasks: list[str] = field(default_factory=list)
    user_instructions: list[str] = field(default_factory=list)
    timeline: list[dict[str, Any]] = field(default_factory=list)
    available_tools: list[str] = field(default_factory=list)
    wake_policy: str = "balanced"
    aggressiveness: int = 5
    model_name: str = "llama-3.3-70b-versatile"
    temperature: float = 0.3


@dataclass
class AgentDecision:
    reasoning: str
    tools_to_execute: list[dict[str, Any]]
    memory_updates: list[dict[str, str]]
    next_wake_hours: float | None
    should_close: bool = False
    timeline_notes: str = ""


@dataclass
class WakeClassification:
    should_wake: bool
    reason: str
    confidence: float
