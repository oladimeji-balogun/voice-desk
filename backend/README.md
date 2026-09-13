# VoiceDesk Backend

FastAPI service responsible for LiveKit access-token issuance and session lifecycle.
In Milestone 1 it provides token issuance and health checks. Order/customer APIs and
Postgres persistence arrive in later milestones.

## Setup

```bash
cd backend
uv sync --extra dev
```

Copy the repo-root `.env.example` to `.env` and fill in your LiveKit credentials.

## Run

```bash
# from the backend/ directory, with the repo-root .env populated
uv run uvicorn app.main:app --reload --port 8000
```

## Endpoints (Milestone 1)

| Method | Path                             | Purpose                                          |
| ------ | -------------------------------- | ------------------------------------------------ |
| POST   | `/api/voice/session`             | Create session, return LiveKit token + room name |
| DELETE | `/api/voice/session/{session_id}`| End session (in-memory cleanup for now)          |
| GET    | `/api/health`                    | Health check                                     |
