from app.agents.base import BaseAgent
from app.core.context import SharedContext
from app.core.llm import call_llm

class CompressionAgent(BaseAgent):
    def execute(self, context: SharedContext) -> SharedContext:
        # Keep tool outputs intact (lossless), compress conversation history
        history_str = "\n".join([str(msg) for msg in context.conversation_history])
        prompt = f"Summarize this conversation lossily, keeping the core ideas:\n{history_str}"
        summary = call_llm([{"role": "user", "content": prompt}])
        context.conversation_history = [{"role": "system", "content": f"Compressed summary: {summary}"}]
        return context
