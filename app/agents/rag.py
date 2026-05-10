from app.agents.base import BaseAgent
from app.core.context import SharedContext
from app.core.llm import call_llm_json
from app.tools.web_search import search_web

PROMPT = """You are a RAG Agent. Perform multi-hop reasoning using the retrieved chunks.
Provide an answer and cite which chunk contributed to which part.
Output JSON:
{
  "answer": "...",
  "citations": [{"chunk_id": "...", "text": "..."}]
}
"""

class RAGAgent(BaseAgent):
    def execute(self, context: SharedContext) -> SharedContext:
        # 1. Fetch chunks via web search
        search_res = search_web(context.query)
        chunks = search_res.get("results", [])
        context.retrieved_chunks = chunks
        
        # 2. Reason over chunks
        messages = [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": f"Query: {context.query}\nChunks: {chunks}"}
        ]
        res = call_llm_json(messages)
        
        # Add to context
        context.conversation_history.append({"role": "rag_agent", "content": res})
        self._check_and_add_context(str(res))
        return context
