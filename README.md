# ReturnOS

ReturnOS is a portfolio-grade reverse logistics and fraud-aware returns platform built with FastAPI, React, Postgres, and Redis. It focuses on item-level returns, explainable fraud scoring, partial refunds, and event-safe refund orchestration.

## Tech Stack

- Backend: FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, Postgres, Redis
- Frontend: React, Vite, TypeScript, Tailwind CSS, React Query, Zustand
- Quality: pytest, Ruff, GitHub Actions
- Observability: structured logging, Prometheus metrics
- Local orchestration: Docker Compose

## Project Structure

```text
returnos/
  backend/
  frontend/
  docs/
  docker-compose.yml
```

## Quick Start

1. Copy `.env.example` to `.env` if you want to override defaults.
2. Start the stack:

   ```bash
   docker compose up --build
   ```

3. Open:
   - Frontend: `http://localhost:5173`
   - Backend API docs: `http://localhost:8000/docs`

## Core Flows

- Create or import an order
- Create a return request from order items
- Review and inspect individual return items
- Run explainable fraud checks with weighted signals
- Trigger idempotent refunds backed by an outbox and audit log

## Documentation

- [Architecture](docs/architecture.md)
- [Database schema](docs/database-schema.md)
- [API spec](docs/api-spec.md)
- [Deployment guide](docs/deployment.md)

## Development Standards

- Feature branches from `main`
- Keep backend business logic inside services, not routers
- Version all public APIs under `/api/v1`
- Add tests for new business-critical flows before merging
