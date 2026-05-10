import os
import json
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
from typing import List, Dict, Any, Optional

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def call_llm(
    messages: List[Dict[str, str]], 
    model: str = "llama3-8b-8192", 
    response_format: Optional[Dict] = None,
    temperature: float = 0.0
) -> str:
    """Calls Groq API."""
    kwargs = {
        "messages": messages,
        "model": model,
        "temperature": temperature,
    }
    if response_format:
        kwargs["response_format"] = response_format
        
    completion = client.chat.completions.create(**kwargs)
    return completion.choices[0].message.content

def call_llm_json(
    messages: List[Dict[str, str]], 
    model: str = "llama3-8b-8192"
) -> Dict[str, Any]:
    """Calls Groq API and parses JSON output."""
    res = call_llm(messages, model, response_format={"type": "json_object"})
    try:
        return json.loads(res)
    except json.JSONDecodeError:
        return {"error": "Failed to parse JSON", "raw": res}
