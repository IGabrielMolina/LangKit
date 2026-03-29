 [Leer en Español 🇪🇸](README.es.md)

# LangKit: AI Ticket Intelligence
## Autonomous Agent powered by LangGraph

A professional support ticket classification and response system designed for local execution with **zero infrastructure costs** and maximum data privacy.

---

## Key Features

- **Robust Orchestration:** Powered by **LangGraph** to manage logic flows through Directed Acyclic Graphs (DAG), ensuring consistent states and feedback loops.
- **Local Inference:** Seamless integration with **Ollama** to run local LLMs without relying on paid APIs or cloud services.
- **Strict Validation:** Data schemas validated with **Pydantic** for both input (API) and model output (Structured JSON), eliminating format hallucinations and reducing dependence on non-deterministic model nature.
- **Preventive Persistence (Write-Ahead Pattern):** Initial saving system to ensure traceability for every ticket, even in the event of critical inference failures.
- **Portable Deployment:** Optimized **Docker Compose** configuration using `network: host` mode for native GPU access without extra UFW exceptions or complex setup steps.

## Tech Stack

| Component | Technology |
| :--- | :--- |
| **Backend** | FastAPI |
| **AI Orchestrator** | LangGraph + LiteLLM |
| **LLM Engine** | Ollama (qwen2.5-coder:14b) (Reasoning explained below) |
| **Database** | SQLite |
| **Frontend** | Streamlit |
| **Infrastructure** | Docker / Docker Compose |

## 📊 System Architecture

The following diagram details the data flow from ticket reception to final classification and definitive persistence:

```mermaid
sequenceDiagram
    actor U as User
    participant API as FastAPI
    participant DB as SQLite
    participant LG as LangGraph (AI)
    participant OLL as Ollama (GPU)

    U->>API: POST /ticket JSON
    Note over API: Pydantic Validation (Request)

    rect rgb(40, 45, 60)
    Note right of API: Preventive Persistence
    API->>DB: INSERT initial ticket (text, timestamp)
    DB-->>API: Return ticket_id
    end

    API->>LG: Start Graph (ticket_id + text)
    
    LG->>OLL: Structured Inference (JSON Schema)
    Note over OLL: qwen2.5-coder:14b
    OLL-->>LG: Classified JSON

    Note over LG: Pydantic Validation (Response)
    
    rect rgb(40, 45, 60)
    Note right of LG: Final Update
    LG->>DB: UPDATE ticket #{id} (category, priority, reply)
    DB-->>LG: OK
    end

    LG-->>API: Final State
    API-->>U: 200 Success (Full Data)
```

## Design Decisions: Why Qwen2.5-Coder 14B?

I selected the **Qwen2.5-Coder 14B** model based on performance benchmarks and operational efficiency:
1. **Logic Specialization:** Its code-focused training makes it superior in generating structured JSON and understanding complex technical instructions.
2. **Hardware Efficiency:** Requiring ~9GB of VRAM (4-bit quantization), it allows fluid execution on standard desktop GPUs, efficiently meeting the **zero-cost** goal.
3. **Privacy:** By processing everything on the local host, sensitive ticket data never leaves the client's infrastructure.

## Installation and Usage

### Prerequisites
- Docker and Docker Compose (Linux with NVIDIA support recommended).
- [Ollama](https://ollama.ai/) installed on the host with the model downloaded:
```bash
ollama pull qwen2.5-coder:14b
```

---

## Why LangGraph? (Architectural Justification)

While ticket classification could be solved with a linear script, this project uses **LangGraph** to implement a production-ready **Agentic Design**. The core reasons are:

### 1. Resilience and Feedback Loops (Self-Correction)
Unlike traditional linear chains, LangGraph handles cycles. If the LLM returns malformed JSON or an inconsistent classification, the graph can reroute the flow to a retry or correction node, ensuring the system doesn't fail on unexpected AI responses.

### 2. Atomic State Management
Using a global `State` within the graph allows each node (Classification, Persistence, Notification) to access previously processed information without passing complex variables between functions. This facilitates traceability and debugging, making the entire process cleaner and more maintainable.

### 3. Scalability and Modularity
The Node-and-Edge based architecture allows the system to grow without generating "spaghetti code."
* **Today:** It classifies and saves to the database.
* **Tomorrow:** An "Email Notification" or "Sentiment Analysis" node can be added simply by connecting a new node to the existing graph, without altering current component logic.

### 4. Separation of Concerns
LangGraph allows us to isolate **Business Logic** (which nodes exist) from **Inference Logic** (what the LLM says). This turns the system into a maintainable, testable, and professional piece of software, moving away from fragile "single-function" prototypes.

---

## Deployment
1. Clone the repository.
2. Create a `.env` file based on `.env.example`:
```text
MODEL_1_API_BASE=http://localhost:11434
MODEL_1_NAME=ollama/qwen2.5-coder:14b
```
3. Spin up the services:
```bash
docker compose up -d --build
```
4. Access the admin dashboard at `http://localhost:8501`.

---
Developed as a scalable and private solution for technical support workflow automation.