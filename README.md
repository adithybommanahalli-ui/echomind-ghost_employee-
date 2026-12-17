# EchoMind — Organizational Memory System

<p align="center">
  <strong>An AI-powered organizational memory system that helps teams recover and reuse knowledge from past incidents.</strong>
</p>

<p align="center">
  <a href="https://github.com/adithybommanahalli-ui/echomind-ghost_employee-">Repository</a>
  ·
  <a href="https://github.com/adithybommanahalli-ui/echomind-ghost_employee-/issues">Issues</a>
</p>

## Illustrated walkthrough

[![Trace an answer back to a past incident](docs/walkthrough.gif)](https://raw.githubusercontent.com/adithybommanahalli-ui/echomind-ghost_employee-/main/docs/walkthrough.mp4)

[Download the 12-second video with sound (MP4)](https://raw.githubusercontent.com/adithybommanahalli-ui/echomind-ghost_employee-/main/docs/walkthrough.mp4)

## Overview

**EchoMind** is an AI organizational memory platform designed to solve a common engineering problem: valuable operational knowledge exists somewhere, but becomes difficult to retrieve when the people who originally handled an incident are unavailable.

Instead of acting as a generic chatbot, EchoMind combines **historical incident data, persistent memory, semantic retrieval, model routing, and LLM generation** to answer operational questions using the organization's own history.

The core workflow is:

```text
Question from engineer
        │
        ▼
   Query routing
        │
        ▼
┌─────────────────────┐
│ Semantic memory     │
│ + incident search   │
└──────────┬──────────┘
           │
           ▼
   Relevant context
           │
           ▼
     Groq LLM
           │
           ▼
 Grounded response
           │
           ├── Sources
           ├── Model used
           ├── Token usage
           └── Latency
```

## Why EchoMind?

Organizations accumulate valuable operational knowledge in incident tickets, postmortems, troubleshooting sessions, and internal conversations. The problem is not necessarily that the information is missing; it is that the information is **unreachable at the moment it is needed**.

Traditional keyword search has an important limitation: engineers often describe **symptoms**, while historical incidents describe **causes**.

For example:

> "The API is intermittently slow and CPU looks normal."

A keyword search may return unrelated API incidents. A semantic memory layer can surface historically related problems such as connection-pool exhaustion, keepalive misconfiguration, or client reconnection issues.

EchoMind is built around this idea: **organizational knowledge should remain useful even when the original expert is unavailable.**

## Core Features

### AI-powered contextual querying

Ask natural-language questions about previous incidents and operational behavior. EchoMind retrieves relevant organizational memories and historical incidents before generating an answer.

### Persistent organizational memory

Memory is designed to survive across interactions instead of resetting after a chat session. Hindsight is used as the primary persistent memory layer, with MongoDB available as a fallback.

### Incident management

Store and retrieve structured incidents containing information such as title, description, resolution, severity, team, tags, and timestamps.

### Semantic incident retrieval

Queries can be matched against historical incidents based on operational meaning rather than exact keyword matches.

### Intelligent model routing

The query pipeline uses a routing layer to select an appropriate Groq model according to the request. The response also exposes routing information so users can understand which model tier handled the query and why.

### Grounded LLM responses

The query pipeline retrieves organizational context before generating the response. This is intended to reduce unsupported speculation and keep answers connected to actual stored organizational knowledge.

### Confidence and source visibility

Responses expose memory sources, model routing information, token usage, and latency so users can evaluate the answer instead of treating the model as an opaque oracle.

### Analytics

Runtime analytics track model usage, token consumption, latency, routing decisions, and query activity.

### Feedback collection

Users can mark whether a query response was helpful, allowing future analysis of response quality.

## Architecture

```text
┌──────────────────────────────────────────────────────────┐
│                     Next.js Frontend                     │
│                                                          │
│  Query Interface │ Incidents │ Employees │ Analytics    │
│  Memory Graph    │ Settings  │ Dashboard                │
└───────────────────────────┬──────────────────────────────┘
                            │ HTTP / JSON
                            ▼
┌──────────────────────────────────────────────────────────┐
│                    FastAPI Backend                       │
│                                                          │
│ Auth │ Query │ Incidents │ Employees │ Analytics         │
│ Memory │ Settings │ Health                               │
└───────────────┬──────────────────────┬───────────────────┘
                │                      │
                ▼                      ▼
        ┌──────────────┐       ┌─────────────────┐
        │   MongoDB    │       │ Hindsight       │
        │ Persistence  │       │ Persistent      │
        │ + analytics  │       │ Memory Layer    │
        └──────────────┘       └────────┬────────┘
                                        │
                                        ▼
                               ┌─────────────────┐
                               │ Query Routing   │
                               │ cascadeflow*    │
                               └────────┬────────┘
                                        │
                                        ▼
                               ┌─────────────────┐
                               │     Groq LLM    │
                               │ Fast / Smart    │
                               └─────────────────┘

* Optional dependency; the backend includes fallback behavior.
```

## Query Pipeline

The main `/api/query` flow performs several operations:

1. Receives the user's query.
2. Routes the request to an appropriate model tier.
3. Recalls relevant persistent memories.
4. Searches similar historical incidents.
5. Sends the retrieved context to the selected Groq model.
6. Returns the generated answer together with memory sources and runtime metadata.
7. Stores query information for analytics.
8. Records the interaction back into memory asynchronously.
9. Accepts optional user feedback on whether the response was helpful.

The repository implements the core query orchestration using asynchronous FastAPI operations and parallel memory/incident retrieval. 

## Main Application Surfaces

The frontend includes dedicated interfaces for:

| Route / Surface | Purpose |
|---|---|
| `/` | Main EchoMind dashboard / query experience |
| `/incidents` | Browse and manage operational incidents |
| `/employees` | Employee-related organizational information |
| `/analytics` | Runtime and model analytics |
| `/memory` | Explore organizational memory / knowledge graph |
| `/settings` | Application configuration |

## Technology Stack

### Frontend

- Next.js 16
- React 19
- TypeScript
- Tailwind CSS
- Radix UI
- Recharts
- React Hook Form
- Zod
- Lucide React
- Vercel Analytics

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- Motor for asynchronous MongoDB access
- JWT authentication
- Passlib / bcrypt
- HTTPX

### AI / Memory

- Groq LLM API
- Hindsight persistent memory
- cascadeflow model routing (optional with fallback behavior)
- Semantic incident retrieval

### Storage

- MongoDB

## Repository Structure

```text
.
├── frontend/                    # Standalone Next.js dashboard
├── article.md                    # Project / technical article
├── backend/
│   ├── app/
│   │   ├── analytics/             # Analytics frontend page
│   │   ├── employees/             # Employees frontend page
│   │   ├── incidents/             # Incidents frontend page
│   │   ├── memory/                # Memory / graph frontend page
│   │   ├── routes/                # FastAPI routes
│   │   ├── services/              # Memory, LLM, routing and domain services
│   │   ├── models/                # Data models
│   │   ├── schemas/               # Request/response schemas
│   │   ├── database/              # MongoDB connection and indexes
│   │   ├── middleware/            # Authentication middleware
│   │   ├── config/                # Environment/settings management
│   │   ├── main.py                # FastAPI application entry point
│   │   └── globals.css             # Frontend styling
│   ├── package.json               # Next.js dependencies/scripts
│   ├── requirements.txt           # Python dependencies
│   ├── .env.example               # Environment variable template
│   └── README.md                  # Backend-specific notes
└── README.md                      # Project overview and setup
```

> Both `frontend/` and `backend/` contain a Next.js app. The steps below use the copy in `backend/` alongside FastAPI.

## Requirements

Install the following before running EchoMind locally:

- Node.js
- Python 3.10+ recommended
- MongoDB, either locally or through MongoDB Atlas
- A Groq API key
- A Hindsight API key when using the external Hindsight memory service

Optional integrations:

- `hindsight-client`
- `cascadeflow`

The Python requirements file comments these integrations as optional because the application contains fallback behavior. 

## Environment Variables

Create an environment file based on `backend/.env.example`:

```env
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB=echomind
GROQ_API_KEY=gsk_your_key_here
HINDSIGHT_API_KEY=hs_your_key_here
JWT_SECRET=change-this-in-production
GROQ_FAST_MODEL=qwen/qwen3-32b
GROQ_SMART_MODEL=openai/gpt-oss-120b
DAILY_TOKEN_BUDGET=50000
```

### Important

Never commit real API keys, database passwords, JWT secrets, or other credentials to GitHub.

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/adithybommanahalli-ui/echomind-ghost_employee-.git
cd echomind-ghost_employee-
```

### 2. Set up the Python backend

```bash
cd backend
python -m venv .venv
```

#### Windows

```bash
.venv\Scripts\activate
```

#### macOS / Linux

```bash
source .venv/bin/activate
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Copy the environment template and configure your credentials:

```bash
copy .env.example .env
```

On macOS/Linux:

```bash
cp .env.example .env
```

### 3. Seed demo data

From the `backend` directory:

```bash
python -m seed.seed_data
```

### 4. Start the FastAPI API

```bash
uvicorn app.main:app --reload --port 8000
```

FastAPI will expose interactive API documentation at:

```text
http://localhost:8000/docs
```

Health check:

```text
GET http://localhost:8000/api/health
```

### 5. Start the Next.js frontend

In a second terminal, start from the repository root. Use the bundled dashboard shown here, or substitute `cd frontend` to work on the standalone copy. Start only one dashboard at a time.

```bash
cd backend
npm install
npm run dev
```

The Next.js development server will normally run on:

```text
http://localhost:3000
```

The [bundled home page](backend/app/page.tsx) and [standalone home page](frontend/app/page.tsx) both import sample data. Check live API responses in [FastAPI’s interactive docs](http://localhost:8000/docs) when testing the database connection.

## Demo Login

Use a development account created by the seed step. Keep test accounts and their login details local.

For production use, replace demo credentials and configure proper authentication and secret management.

## API Endpoints

### Health

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | API and memory service health |

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/auth/login` | Authenticate a user and receive a session token |

### Query

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/query` | Run a contextual organizational-memory query |
| `POST` | `/api/query/feedback` | Record feedback on a query result |

### Incidents

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/incidents` | List incidents |
| `POST` | `/api/incidents` | Create an incident |
| `GET` | `/api/incidents/{id}` | Retrieve a specific incident |

### Analytics

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/analytics/summary` | Runtime, routing, token, and cost analytics |

### Memory

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/memory/graph` | Retrieve memory / knowledge-graph information |

The exact available routes should be treated as the source of truth in `backend/app/routes/` and the generated OpenAPI documentation at `/docs`.

## Example Query

A typical request to the main AI endpoint looks conceptually like:

```json
{
  "query": "Have we seen API latency spikes caused by connection pool exhaustion before?"
}
```

EchoMind then combines:

```text
Query
  ↓
Model routing
  ↓
Persistent memory recall
  +
Similar incident search
  ↓
Context assembly
  ↓
Groq generation
  ↓
Answer + sources + routing + latency + token usage
```

## Grounded AI Design

EchoMind is intentionally designed around the principle that an organizational assistant should **prefer retrieved organizational knowledge over unsupported assumptions**.

The intended response behavior is:

```text
Relevant historical evidence exists
        ↓
Use the evidence and cite the memory sources

No relevant historical evidence
        ↓
Say that the system could not find a close historical match
```

This reduces the risk of a conversational model presenting plausible but unsupported operational guidance as fact.

## Persistent Memory Model

The memory architecture separates two responsibilities:

### MongoDB

Stores durable application entities such as incidents, users, queries, and analytics data.

### Hindsight

Provides the persistent contextual memory layer used for semantic recall across interactions.

This allows EchoMind to preserve structured application data while also maintaining a retrieval-oriented memory representation.

## Model Routing

EchoMind supports a fast/smart model split configured through environment variables:

```env
GROQ_FAST_MODEL=qwen/qwen3-32b
GROQ_SMART_MODEL=openai/gpt-oss-120b
```

The routing service selects a model tier for each query and returns metadata describing the selected model and the routing reason.

This design allows the application to trade off **latency, reasoning capability, and token cost** depending on the query.

## Analytics

The system tracks runtime information associated with AI requests, including:

- Selected model
- Model tier
- Routing reason
- Tokens used
- Response latency
- Query activity
- Memory retrieval counts
- User feedback

This makes it possible to evaluate both AI quality and infrastructure cost instead of measuring success only by whether a response was generated.

## Development Notes

The project is structured as a combined Next.js + FastAPI application inside the `backend` directory.

The FastAPI application is initialized in `backend/app/main.py`, where it registers:

- Authentication routes
- Query routes
- Incident routes
- Employee routes
- Analytics routes
- Memory routes
- Settings routes

The application also initializes MongoDB indexes during startup and exposes a health endpoint returning both API and memory status.

## Security Considerations

Before using EchoMind with real organizational data:

- Replace the demo login credentials.
- Use a strong random `JWT_SECRET`.
- Store API keys only in environment variables or a secrets manager.
- Restrict MongoDB network access.
- Configure production CORS origins instead of development localhost origins.
- Use HTTPS in production.
- Review access controls around incidents, employee information, and organizational memory.
- Avoid placing confidential data into test/demo environments.

## Limitations

EchoMind is an engineering prototype and should not be treated as a fully hardened enterprise deployment without additional work.

Potential production hardening areas include:

- Full role-based access control
- Team/service-level memory namespaces
- Stronger audit logging
- Production-grade secrets management
- More granular data retention policies
- Better mobile support
- Automatic ingestion from Jira, PagerDuty, Slack, or other operational tools
- More comprehensive evaluation of retrieval quality and LLM grounding

## Future Directions

The project's architecture naturally supports several extensions:

- Automatic ingestion of resolved Jira tickets and PagerDuty incidents
- Slack and meeting transcript ingestion
- Service-aware memory namespaces
- Better semantic ranking and reranking
- Human review workflows for low-confidence answers
- Enterprise authentication / SSO
- More detailed organizational knowledge graphs
- Automated incident summarization and postmortem generation
- Retrieval quality evaluation datasets and benchmarks

## Documentation

The repository includes an engineering article explaining the motivation and architecture in more depth:

- **[article.md](article.md)** — Why organizational memory matters and how EchoMind uses FastAPI, MongoDB, Hindsight, cascadeflow, and Groq.
- **[backend/README.md](backend/README.md)** — Backend-specific quick start and endpoint notes.

## Project Status

EchoMind is an active prototype focused on demonstrating how persistent organizational memory can be combined with LLMs, semantic retrieval, and model routing to support engineering teams during real operational problems.

## Project links

GitHub: [@adithybommanahalli-ui](https://github.com/adithybommanahalli-ui)

---

<p align="center">
  Built to preserve organizational knowledge and make it retrievable when it matters.
</p>

## Author

Aditya Basavaraj
