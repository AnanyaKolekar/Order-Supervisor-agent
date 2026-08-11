from app.agents.types import AgentContext


class MemoryManager:
    """Manages working memory, rolling summaries, and compaction."""

    MAX_WORKING_MEMORY = 20

    def add_working_memory(self, context: AgentContext, content: str, memory_type: str = "observation") -> None:
        context.working_memory.append(f"[{memory_type}] {content}")
        if len(context.working_memory) > self.MAX_WORKING_MEMORY:
            self._compact(context)

    def _compact(self, context: AgentContext) -> None:
        older = context.working_memory[:5]
        summary_chunk = "; ".join(older)
        if context.rolling_summary:
            context.rolling_summary += f" | {summary_chunk}"
        else:
            context.rolling_summary = summary_chunk
        context.working_memory = context.working_memory[5:]

    def apply_updates(self, context: AgentContext, updates: list[dict[str, str]]) -> list[dict[str, str]]:
        applied = []
        for update in updates:
            memory_type = update.get("type", "observation")
            content = update.get("content", "")
            if content:
                self.add_working_memory(context, content, memory_type)
                applied.append(update)
        return applied

    def get_memory_snapshot(self, context: AgentContext) -> dict:
        return {
            "working_memory": context.working_memory.copy(),
            "rolling_summary": context.rolling_summary,
            "pending_tasks": context.pending_tasks.copy(),
            "user_instructions": context.user_instructions.copy(),
        }

    def summarize_for_report(self, context: AgentContext) -> str:
        parts = []
        if context.rolling_summary:
            parts.append(f"Summary: {context.rolling_summary}")
        if context.working_memory:
            parts.append(f"Recent: {'; '.join(context.working_memory[-5:])}")
        if context.pending_tasks:
            parts.append(f"Pending: {'; '.join(context.pending_tasks)}")
        return " | ".join(parts) if parts else "No significant memory accumulated."
