from app.agents.base import BaseAgent
from app.core.context import SharedContext
from app.core.llm import call_llm_json

PROMPT = """You are a Critique Agent. Review the conversation history and outputs.
Assign a structured confidence score per claim, and flag specific spans of text you disagree with.
Output JSON:
{
  "confidence_scores": [{"claim": "...", "score": 0.9}],
  "flags": [{"span": "...", "reason": "..."}]
}
"""

class CritiqueAgent(BaseAgent):
    def execute(self, context: SharedContext) -> SharedContext:
        messages = [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": f"History: {context.conversation_history}"}
        ]
        res = call_llm_json(messages)
        context.critique_flags = res.get("flags", [])
        
        context.conversation_history.append({"role": "critique_agent", "content": res})
        self._check_and_add_context(str(res))
        return context
