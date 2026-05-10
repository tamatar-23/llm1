from app.agents.base import BaseAgent
from app.core.context import SharedContext
from app.core.llm import call_llm_json

PROMPT = """You are a Synthesis Agent. Merge outputs from all sub-agents, resolve contradictions flagged by the Critique Agent, and produce a final answer.
Include a provenance map linking each sentence to its source.
Output JSON:
{
  "final_answer": "...",
  "provenance_map": {"Sentence 1...": "rag_agent, chunk_1"}
}
"""

class SynthesisAgent(BaseAgent):
    def execute(self, context: SharedContext) -> SharedContext:
        messages = [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": f"Query: {context.query}\nHistory: {context.conversation_history}\nFlags: {context.critique_flags}"}
        ]
        res = call_llm_json(messages)
        context.final_answer = res.get("final_answer", "")
        context.provenance_map = res.get("provenance_map", {})
        
        context.conversation_history.append({"role": "synthesis_agent", "content": res})
        self._check_and_add_context(str(res))
        return context
