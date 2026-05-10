import os
import json
from dotenv import load_dotenv
load_dotenv()
from celery import Celery
import redis

celery_app = Celery(
    "worker",
    broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://localhost:6379/0")
)

redis_client = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))

@celery_app.task
def run_orchestrator_job(job_id: str, query: str):
    from app.agents.orchestrator import Orchestrator
    from app.core.context import ContextBudgetManager
    
    redis_client.publish(f"job_{job_id}", json.dumps({"event": "agent_start", "data": '{"agent_id": "orchestrator", "message": "Starting job"}'}))
    
    budget_manager = ContextBudgetManager()
    orchestrator = Orchestrator(budget_manager)
    
    # Run the dynamic pipeline
    context = orchestrator.run(query)
    
    redis_client.publish(f"job_{job_id}", json.dumps({"event": "end", "data": '{"status": "completed"}'}))
    return {"job_id": job_id, "final_answer": context.final_answer}
