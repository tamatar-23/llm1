from app.core.context import SharedContext, ContextBudgetManager
from app.core.llm import call_llm, call_llm_json

class BaseAgent:
    def __init__(self, agent_id: str, budget_manager: ContextBudgetManager, budget: int = 2000):
        self.agent_id = agent_id
        self.budget_manager = budget_manager
        self.budget_manager.declare_budget(self.agent_id, budget)

    def _check_and_add_context(self, text: str) -> bool:
        return self.budget_manager.add_to_context(self.agent_id, text)

    def execute(self, context: SharedContext) -> SharedContext:
        raise NotImplementedError
