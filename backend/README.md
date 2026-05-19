# EchoMind API

AI Organizational Memory System — FastAPI backend with MongoDB, Groq LLM, and Hindsight persistent memory.

## Quick start

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
copy .env.example .env   # add GROQ_API_KEY and HINDSIGHT_API_KEY
python -m seed.seed_data
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

## Health check

```bash
curl http://localhost:8000/api/health
```

## Demo login

- Email: `admin@echomind.ai`
- Password: `echomind2024`

## Key endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/auth/login` | JWT login |
| GET | `/api/incidents` | List incidents |
| POST | `/api/query` | AI query (hero endpoint) |
| GET | `/api/analytics/summary` | Routing & cost analytics |
| GET | `/api/memory/graph` | Knowledge graph |

All responses: `{ success, message, data, metadata }` with camelCase fields in `data`.

## Stack

- FastAPI + Motor (async MongoDB)
- Groq (LLM) + cascadeflow (routing)
- Hindsight (persistent memory, with MongoDB fallback)
