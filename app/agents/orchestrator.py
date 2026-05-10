from typing import List
from app.core.context import SharedContext, ContextBudgetManager
from app.agents.decomposition import DecompositionAgent
from app.agents.rag import RAGAgent
from app.agents.critique import CritiqueAgent
from app.agents.synthesis import SynthesisAgent
from app.core.llm import call_llm_json

class Orchestrator:
    def __init__(self, budget_manager: ContextBudgetManager):
        self.budget_manager = budget_manager
        self.agents = {
            "decomposition": DecompositionAgent("decomposition", budget_manager),
            "rag": RAGAgent("rag", budget_manager),
            "critique": CritiqueAgent("critique", budget_manager),
            "synthesis": SynthesisAgent("synthesis", budget_manager),
        }

    def run(self, query: str) -> SharedContext:
        context = SharedContext(query=query, original_query=query)
        
        loop_count = 0
        max_loops = 5
        
        current_agent = "decomposition"
        
        while loop_count < max_loops:
            if current_agent not in self.agents:
                break
                
            agent = self.agents[current_agent]
            context = agent.execute(context)
            
            # Dynamic routing decision
            routing_prompt = f"Given the context: {context.conversation_history}, what is the next agent to call? Choose from: [rag, critique, synthesis, end]. Output JSON: {{'next_agent': '...'}}"
            res = call_llm_json([{"role": "user", "content": routing_prompt}])
            next_agent = res.get("next_agent", "end")
            
            if next_agent == "end":
                break
                
            current_agent = next_agent
            loop_count += 1
            
        return context
