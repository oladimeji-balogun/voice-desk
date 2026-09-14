# ── Build stage ──────────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
COPY voicedesk_agent/ voicedesk_agent/

RUN uv sync --frozen --no-dev

# ── Runtime stage ─────────────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

WORKDIR /app

RUN useradd --create-home --uid 1000 voicedesk
USER voicedesk

COPY --from=builder --chown=voicedesk /app/.venv /app/.venv
COPY --from=builder --chown=voicedesk /app/voicedesk_agent /app/voicedesk_agent

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

CMD ["python", "-m", "voicedesk_agent.worker", "start"]
