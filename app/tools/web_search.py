import os
from dotenv import load_dotenv
load_dotenv()
from tavily import TavilyClient

def search_web(query: str, max_results: int = 3) -> dict:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return {"error": "TAVILY_API_KEY not found"}
        
    client = TavilyClient(api_key=api_key)
    try:
        response = client.search(query=query, search_depth="basic", max_results=max_results)
        return {"status": "success", "results": response.get("results", [])}
    except Exception as e:
        return {"status": "error", "error": str(e)}
