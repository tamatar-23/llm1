import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Float, JSON, ForeignKey, Integer, Boolean
from app.db.database import Base

class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    query = Column(Text, nullable=False)
    status = Column(String, default="pending")  # pending, running, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    result = Column(JSON, nullable=True)

class ExecutionTrace(Base):
    __tablename__ = "execution_traces"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String, ForeignKey("jobs.id"))
    agent_id = Column(String, nullable=False)
    event_type = Column(String, nullable=False)  # agent_start, tool_call, tool_result, agent_end, budget_violation
    input_data = Column(JSON, nullable=True)
    output_data = Column(JSON, nullable=True)
    latency_ms = Column(Float, nullable=True)
    token_count = Column(Integer, default=0)
    policy_violations = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class EvalRun(Base):
    __tablename__ = "eval_runs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    category = Column(String, nullable=False)  # baseline, ambiguous, adversarial
    query = Column(Text, nullable=False)
    expected_result = Column(JSON, nullable=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class EvalScore(Base):
    __tablename__ = "eval_scores"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    eval_run_id = Column(String, ForeignKey("eval_runs.id"))
    dimension = Column(String, nullable=False)  # correctness, citation_accuracy, contradiction_resolution, etc.
    score = Column(Float, nullable=False)
    justification = Column(Text, nullable=False)

class Prompt(Base):
    __tablename__ = "prompts"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class PromptProposal(Base):
    __tablename__ = "prompt_proposals"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String, nullable=False)
    original_prompt_id = Column(String, ForeignKey("prompts.id"))
    proposed_content = Column(Text, nullable=False)
    diff = Column(Text, nullable=False)
    justification = Column(Text, nullable=False)
    status = Column(String, default="pending")  # pending, approved, rejected
    created_at = Column(DateTime, default=datetime.utcnow)
