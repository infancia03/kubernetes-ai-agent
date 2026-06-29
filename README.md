# AI Kubernetes Agent

An on-demand AI Kubernetes troubleshooting agent foundation.

## Services

- `backend`: FastAPI orchestrator
- `frontend`: Next.js user interface

## Run With Docker

```bash
docker compose up --build
```

Open:

- Frontend: http://localhost:3000
- Backend health: http://localhost:8000/health
- Investigation endpoint: `POST http://localhost:8000/investigate`

## Environment

Backend variables live in `backend/.env.example`:

```env
OPENROUTER_API_KEY=
OPENROUTER_MODEL=
KUBECONFIG_PATH=
```

Frontend variables live in `frontend/.env.example`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Current Scope

This version includes Kubernetes evidence gathering through `kubectl`.
It does not implement AI reasoning, OpenRouter calls, InsForge integration,
authentication, or realtime updates.

## Kubernetes Investigation

The backend exposes `POST /investigate`, which collects:

- Pod health and problematic pod states
- Concise logs for problematic pods
- Warning events and common failure reasons
- Deployment replica and condition issues
- Service and endpoint networking findings
