from app.agents.base import BaseAgent
from app.core.context import SharedContext
from app.core.llm import call_llm_json

PROMPT = """You are a Decomposition Agent. Break the user query down into a dependency graph of sub-tasks.
Output a JSON with:
{
  "sub_tasks": [
    {"id": "task_1", "description": "...", "dependencies": []},
    {"id": "task_2", "description": "...", "dependencies": ["task_1"]}
  ]
}
"""

class DecompositionAgent(BaseAgent):
    def execute(self, context: SharedContext) -> SharedContext:
        messages = [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": f"Query: {context.query}"}
        ]
        res = call_llm_json(messages)
        context.sub_tasks = res.get("sub_tasks", [])
        self._check_and_add_context(str(res))
        return context
