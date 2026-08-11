# Order Supervisor AI

A production-quality AI-powered Order Supervisor platform that manages one long-running Temporal Workflow per order. Built for the SagePilot AI Internship Assignment.

## Overview

Order Supervisor AI demonstrates:

- **Long-running workflows** using Temporal (sleep/wake, signals, timers)
- **Event-driven AI orchestration** with a modular agent runtime
- **AI memory management** (working memory, rolling summaries, compaction)
- **Tool execution** via Temporal Activities
- **Human-in-the-loop** instruction injection during workflow execution
- **Complete dashboard** for monitoring and control

## Architecture

```
┌─────────────┐     REST API     ┌──────────────┐     Signals     ┌──────────────────┐
│  Next.js    │ ◄──────────────► │   FastAPI    │ ◄─────────────► │ Temporal Worker  │
│  Dashboard  │                  │   Backend    │                 │ OrderSupervisor  │
└─────────────┘                  └──────┬───────┘                 │    Workflow      │
                                        │                          └────────┬─────────┘
                                        ▼                                   │
                                 ┌──────────────┐                          ▼
                                 │  PostgreSQL  │                  ┌──────────────────┐
                                 └──────────────┘                  │  Agent Runtime   │
                                                                    │ Planner/Memory/  │
                                                                    │ Tools/Timeline   │
                                                                    └──────────────────┘
```

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | Next.js 15, TypeScript, Tailwind CSS, shadcn-style UI, TanStack Query, Zustand, React Hook Form, Zod, Recharts |
| Backend | Python 3.12+, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2 |
| Workflow | Temporal Python SDK |
| AI | LangGraph-compatible runtime, Groq API (LangChain Groq integration) |
| Database | PostgreSQL (async) |
| Infrastructure | PostgreSQL and Temporal services running locally or on your preferred host |

## Folder Structure

```
backend/
  app/
    api/routes/       # REST endpoints
    agents/           # AI runtime (planner, memory, tools, wake classifier)
    workflows/        # Temporal workflow definitions
    activities/       # Temporal activities (AI inference, tools, persistence)
    models/           # SQLAlchemy models
    repositories/     # Data access layer
    services/         # Business logic
    temporal/         # Worker entry point
  alembic/            # Database migrations
  tests/              # Unit & integration tests

frontend/
  app/                # Next.js App Router pages
  components/         # UI components
  services/           # API client
  store/              # Zustand state
  types/              # TypeScript types

architecture/         # Temporal dynamic config
.env.example
```

## Quick Start (Local Development)

```bash
# 1. Copy environment variables
cp .env.example .env
# Edit .env and add your GROQ_API_KEY (optional — works without it using rule-based AI)

# 2. Ensure the required services are available
# - PostgreSQL running on localhost:5432
# - Temporal server running on localhost:7233

# 3. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python -m app.scripts.seed
uvicorn app.main:app --reload --port 8000

# 4. Worker (separate terminal)
python -m app.temporal.worker

# 5. Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

The application is expected to run against locally available PostgreSQL and Temporal services. Migrations and seed data should be applied manually as shown above.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://...` |
| `TEMPORAL_SERVER` | Temporal gRPC address | `localhost:7233` |
| `TEMPORAL_NAMESPACE` | Temporal namespace | `default` |
| `GROQ_API_KEY` | Groq API key | (empty = rule-based fallback) |
| `MODEL_NAME` | Groq model name | `llama-3.3-70b-versatile` |
| `NEXT_PUBLIC_API_URL` | Backend URL for frontend | `http://localhost:8000` |

## API Documentation

Interactive docs available at `http://localhost:8000/docs` when the backend is running.

### Key Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/supervisors` | Create supervisor template |
| GET | `/api/supervisors` | List supervisors |
| POST | `/api/runs` | Start order workflow |
| GET | `/api/runs/{id}` | Get run details |
| POST | `/api/runs/{id}/events` | Inject event |
| POST | `/api/runs/{id}/instructions` | Inject instruction |
| POST | `/api/runs/{id}/pause` | Pause workflow |
| POST | `/api/runs/{id}/resume` | Resume workflow |
| POST | `/api/runs/{id}/terminate` | Terminate workflow |
| GET | `/api/runs/{id}/summary` | Get final report |
| GET | `/api/metrics` | Dashboard metrics |

## Workflow Lifecycle

```
Start → Initialize → AI Inference → Execute Tools → Update Memory → Sleep
  ↑                                                                    │
  └── Signal (event/instruction) or Timer Expiry ──────────────────────┘
  → Terminal State → Final Report → End
```

## Testing

```bash
# Backend tests
cd backend && pytest -v

# Frontend tests
cd frontend && npx vitest run
```

## Screenshots

> Placeholder: Add screenshots of Dashboard, Run Details, and Temporal UI here.

## Future Improvements

- WebSocket live updates for run status
- Multi-tenant supervisor isolation
- Custom tool plugin system
- Workflow replay visualization
- Prometheus metrics export
- Authentication & RBAC

## License

MIT
