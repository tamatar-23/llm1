from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import tiktoken

class SharedContext(BaseModel):
    query: str
    original_query: str
    sub_tasks: List[Dict[str, Any]] = Field(default_factory=list)
    retrieved_chunks: List[Dict[str, Any]] = Field(default_factory=list)
    critique_flags: List[Dict[str, Any]] = Field(default_factory=list)
    tool_outputs: List[Dict[str, Any]] = Field(default_factory=list)
    conversation_history: List[Dict[str, Any]] = Field(default_factory=list)
    final_answer: Optional[str] = None
    provenance_map: Optional[Dict[str, str]] = None

class ContextBudgetManager:
    def __init__(self, max_tokens: int = 8000, model_name: str = "gpt-3.5-turbo"):
        self.max_tokens = max_tokens
        self.model_name = model_name
        try:
            self.encoding = tiktoken.encoding_for_model(model_name)
        except KeyError:
            self.encoding = tiktoken.get_encoding("cl100k_base")
        self.agent_budgets: Dict[str, int] = {}
        self.current_usage: Dict[str, int] = {}

    def declare_budget(self, agent_id: str, budget: int):
        self.agent_budgets[agent_id] = budget
        self.current_usage[agent_id] = 0

    def get_remaining_budget(self, agent_id: str) -> int:
        if agent_id not in self.agent_budgets:
            return self.max_tokens
        return max(0, self.agent_budgets[agent_id] - self.current_usage.get(agent_id, 0))

    def count_tokens(self, text: str) -> int:
        return len(self.encoding.encode(text))
        
    def add_to_context(self, agent_id: str, text: str) -> bool:
        """Returns False if budget exceeded, True otherwise"""
        tokens = self.count_tokens(text)
        current = self.current_usage.get(agent_id, 0)
        limit = self.agent_budgets.get(agent_id, self.max_tokens)
        
        if current + tokens > limit:
            return False
            
        self.current_usage[agent_id] = current + tokens
        return True
