from app.db.database import SessionLocal
from app.models.domain import EvalScore, PromptProposal
from app.core.llm import call_llm_json

PROMPT = """You are a Meta-Agent. Your task is to identify the worst-performing prompt from the evaluation scores and propose a rewritten version.
You must output a JSON with a structured diff and justification:
{
  "agent_id": "rag",
  "proposed_content": "New prompt content...",
  "diff": "- old\n+ new",
  "justification": "Why it improves the metric..."
}
"""

class MetaAgent:
    def execute(self):
        # Query db for failed evals
        db = SessionLocal()
        
        messages = [{"role": "system", "content": PROMPT}]
        res = call_llm_json(messages)
        
        proposal = PromptProposal(
            agent_id=res.get("agent_id", "rag"),
            proposed_content=res.get("proposed_content", ""),
            diff=res.get("diff", ""),
            justification=res.get("justification", ""),
            status="pending"
        )
        db.add(proposal)
        db.commit()
        db.close()
        return proposal
