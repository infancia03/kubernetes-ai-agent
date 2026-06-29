# Architecture

This project is an on-demand troubleshooting system, not a Kubernetes controller
or operator.

```text
Frontend
    -> FastAPI Backend (Orchestrator)
    -> Kubernetes Investigation Layer
    -> AI Kubernetes Agent
    -> LLM Reasoning
    -> Root Cause + Suggested Fix
    -> Frontend Diagnosis
```

The first milestone only creates the application foundation. Kubernetes
inspection, AI reasoning, authentication, and realtime updates are intentionally
left as placeholders.
