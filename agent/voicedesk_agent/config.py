"""Agent worker configuration, loaded from the repo-root .env when present."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Load repo-root .env (agent/ is one level below the repo root), then a local
# .env if present. Values already in the environment take precedence.
_REPO_ROOT_ENV = Path(__file__).resolve().parents[2] / ".env"
if _REPO_ROOT_ENV.exists():
    load_dotenv(_REPO_ROOT_ENV)
load_dotenv()  # local .env, if any


AGENT_NAME = os.getenv("AGENT_NAME", "voicedesk-agent")

# Greeting persona (placeholder — finalize in spec section 6.4 / Milestone 6).
AGENT_PERSONA_NAME = os.getenv("AGENT_PERSONA_NAME", "Riley")
STORE_NAME = os.getenv("STORE_NAME", "Northwind")

# ── STT (Milestone 2) ──
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY", "")
# Deepgram model + language. nova-3 is the current streaming default.
STT_MODEL = os.getenv("STT_MODEL", "nova-3")
STT_LANGUAGE = os.getenv("STT_LANGUAGE", "en-US")


def stt_configured() -> bool:
    """True when a Deepgram API key is present."""
    return bool(DEEPGRAM_API_KEY)
