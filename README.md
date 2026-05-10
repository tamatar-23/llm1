# Multi-Agent Orchestration System

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Celery](https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)

The Multi-Agent Orchestration System represents a production-grade approach to multi-agent Large Language Model (LLM) orchestration. It is designed from the ground up to handle complex, ambiguous, and multi-step reasoning tasks by employing dynamic routing, adversarial robustness evaluation, and a persistent, self-improving prompt optimization loop. Built for scalability, comprehensive observability, and real-time streaming, the Multi-Agent Orchestration System leverages a sophisticated context budget management system to ensure that reasoning tasks are orchestrated securely and efficiently without exceeding token limits or incurring unnecessary costs.

## Architecture and Core Philosophy

Unlike traditional static chains or hardcoded Directed Acyclic Graphs (DAGs) common in basic LLM applications, the Multi-Agent Orchestration System operates on dynamic routing principles. The system evaluates the conversational state at runtime to determine the most optimal path forward. This prevents catastrophic failures in edge cases and allows the system to autonomously request missing context, critique its own assumptions, and compress memory organically.

The entire infrastructure is decoupled and containerized to ensure resilience in production environments:

- **API Layer (FastAPI)**: Serves as the primary ingress point. It is strictly responsible for request validation, routing, and maintaining long-lived Server-Sent Event (SSE) connections with the client. This allows for real-time, token-by-token streaming of the agent's thought processes.
- **Asynchronous Execution Engine (Celery & Redis)**: The orchestration loop, which involves multiple LLM network calls and tool invocations, is fundamentally I/O bound and unpredictable in duration. Celery workers handle these intensive background tasks, preventing the API threads from blocking, while Redis acts as the high-speed message broker and Pub/Sub mechanism for the SSE streams.
- **Storage and Embedding Layer (PostgreSQL & pgvector)**: Acts as the single source of truth. It stores deterministic execution traces, evaluation scores, raw prompt versions, and high-dimensional vector embeddings for the Retrieval-Augmented Generation (RAG) agent.
- **Inference Engine**: Configured to utilize Groq for exceptionally low-latency inference, which is critical when a single user query might trigger a cascade of ten or more internal agent interactions.

## The Agent Ecosystem

The intelligence of the Multi-Agent Orchestration System is distributed across highly specialized, modular sub-agents. They do not communicate directly; instead, they pass structured mutations through the master Orchestrator using a rigorously typed Context Object.

1. **The Orchestrator**: The central routing node. It assesses the current state of the shared context and determines which specialized agent to invoke next. It enforces policy constraints and handles the failover mechanisms if a sub-agent timeouts or returns malformed data.
2. **Decomposition Agent**: The primary entry point for ambiguous or complex queries. It parses the user's intent and breaks it down into a granular dependency graph of typed sub-tasks, ensuring that dependent operations do not commence until their prerequisites are fulfilled.
3. **Retrieval-Augmented Generation (RAG) Agent**: Responsible for external knowledge grounding. It integrates with Tavily to perform multi-hop searches across the open web, anchoring its assertions to specific retrieved chunks to minimize hallucinations.
4. **Critique Agent**: The adversarial reviewer. It acts as an internal red team, independently evaluating the outputs of previous agents, assigning strict confidence scores, and flagging specific spans of text that contain contradictions or logical fallacies.
5. **Synthesis Agent**: The final compiler. It ingests the raw data, resolves any contradictions flagged by the Critique Agent, and constructs the final user-facing response. It is mandated to generate a precise provenance map, linking every sentence in the final output back to its original source or tool invocation.
6. **Compression Agent**: The memory manager. When the Orchestrator detects that the accumulated conversation history is approaching the maximum allowable token budget, the Compression Agent performs a lossy summarization of conversational filler while strictly preserving structured data, citations, and tool outputs (lossless).
7. **Meta Agent**: The optimization engine. Running asynchronously after evaluation suites, it analyzes historical failures, identifies poorly performing agent prompts, and proposes Git-style diff modifications to improve future performance.
### LLM Orchestration Structure

The system follows a hub-and-spoke orchestration model where the **Orchestrator** maintains the state and manages the lifecycle of each reasoning step.

```mermaid
graph TD
    User([User Query]) --> ORCH[Orchestrator]
    ORCH --> DA[Decomposition Agent]
    DA -- "Sub-tasks" --> ORCH
    ORCH --> RA[RAG Agent]
    RA -- "Knowledge Context" --> ORCH
    ORCH --> CA[Critique Agent]
    CA -- "Confidence Score / Flags" --> ORCH
    ORCH --> SA[Synthesis Agent]
    SA -- "Final Response" --> User
    
    subgraph "Context & Budget"
        ORCH <--> CBM[Context Budget Manager]
        CBM --> Comp[Compression Agent]
    end
    
    subgraph "Continuous Improvement"
        ORCH --> MA[Meta Agent]
        MA -- "Prompt Refinements" --> DB[(PostgreSQL)]
    end
```

#### Key Orchestration Principles:
- **Stateless Sub-Agents**: Specialized agents do not store history; they receive the current `Context` object and return a `Mutation`.
- **Adversarial Looping**: If the **Critique Agent** returns a low confidence score, the Orchestrator can trigger a re-route back to the **RAG** or **Decomposition** agents.
- **Budget-Aware Pruning**: The **Context Budget Manager** monitors token usage in real-time. If the budget is exceeded, it halts the loop and invokes the **Compression Agent** before resuming.

The Multi-Agent Orchestration System agents are equipped with specific tools to interact with the external world. Every tool is wrapped in rigorous try/catch blocks with defined failure contracts (e.g., timeouts, missing data). 

- **Secure Code Execution**: Powered by the E2B Code Interpreter, allowing agents to securely write, execute, and evaluate Python code in an isolated, sandboxed remote environment. 
- **Web Intelligence**: Powered by Tavily, providing search capabilities optimized for autonomous AI agents.
- **Natural Language Database Lookup**: An internal tool that translates natural language requests into SQL, querying the PostgreSQL database to answer analytical questions about its own execution history or attached business datasets.
- **Self-Reflection**: Allows the system to re-read its own session memory to self-correct in flight.

## Evaluation and Continuous Improvement

The Multi-Agent Orchestration System includes a custom, hardcoded evaluation harness containing 15 meticulously designed test cases spanning three categories: Baseline (factual questions), Ambiguous (underspecified intent), and Adversarial (prompt injections and false premises). 

Instead of relying on black-box third-party frameworks, the Multi-Agent Orchestration System uses multi-dimensional scoring logic that evaluates answer correctness, citation accuracy, budget compliance, and the effectiveness of tool selection. The Meta Agent continuously monitors these metrics. When a regression is detected, it generates a proposed prompt rewrite. These rewrites are staged in the database and require explicit human approval via the API before they are injected back into the production pipeline.

## Setup and Deployment

### Option A: Fully Containerized Deployment (Recommended)

Docker Compose abstracts away the complexity of the message brokers and database initialization.

1. Clone the repository to your local machine.
2. Duplicate the `.env.example` file, rename it to `.env`, and populate it with your specific API credentials:
   - `GROQ_API_KEY`: Required for core LLM inference.
   - `E2B_API_KEY`: Required for the secure code execution sandbox.
   - `TAVILY_API_KEY`: Required for web search capabilities.
3. Execute the build and deployment command:
   ```bash
   docker-compose up --build
   ```
4. The system will automatically provision the PostgreSQL database, initialize the Redis broker, start the Celery workers, and expose the FastAPI endpoints on port 8000.

### Option B: Bare-Metal Local Development

If you prefer to run the system natively without Docker, ensure you have Python 3.11+, a local instance of Redis, and PostgreSQL running.

1. Install all required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Configure your `.env` file with the required API keys and local connection strings:
   ```env
   GROQ_API_KEY=your_groq_key
   E2B_API_KEY=your_e2b_key
   TAVILY_API_KEY=your_tavily_key
   DATABASE_URL=postgresql://user:password@localhost:5432/mega_db
   REDIS_URL=redis://localhost:6379/0
   ```
3. Initialize the relational database schemas via Alembic:
   ```bash
   alembic upgrade head
   ```
4. In your first terminal instance, start the Celery worker process:
   ```bash
   celery -A app.worker.celery_app worker --loglevel=info
   ```
5. In your second terminal instance, launch the ASGI FastAPI server:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

## Application Programming Interface (API)

The API is fully documented via Swagger UI, accessible at `http://localhost:8000/docs` once the server is running. The core endpoints include:

- `POST /query`: The primary ingress endpoint. Submits a user query and returns a Server-Sent Event (SSE) stream detailing real-time agent activity and the final synthesized response.
- `GET /trace/{job_id}`: Fetches the complete, deterministic execution trace for any given job, reconstructing the exact sequence of agent decisions, tool calls, latencies, and token counts.
- `GET /eval/summary`: Retrieves an aggregated statistical summary of the latest evaluation runs, segmented by test category and scoring dimension.
- `POST /prompts/{proposal_id}/approve`: Accepts a boolean flag to approve or reject a pending prompt optimization proposed by the Meta Agent.
- `POST /eval/targeted`: Triggers a targeted re-evaluation strictly on previously failed test cases using newly approved prompts, ensuring regressions are fixed without wasting tokens on already-passing tests.
