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


# ── TTS (Milestone 3) ──
CARTESIA_API_KEY = os.getenv("CARTESIA_API_KEY", "")
# Cartesia model + voice. sonic-3 is the current streaming default; the voice id
# is Cartesia's default English voice. Override TTS_VOICE to pick a persona voice.
TTS_MODEL = os.getenv("TTS_MODEL", "sonic-3")
TTS_VOICE = os.getenv("TTS_VOICE", "f786b574-daa5-4673-aa0c-cbe3e8534c02")
TTS_LANGUAGE = os.getenv("TTS_LANGUAGE", "en")

# Greeting spoken when the agent joins a call (spec section 6.4 placeholder).
GREETING = os.getenv(
    "AGENT_GREETING",
    f"Hi, I'm {AGENT_PERSONA_NAME} from {STORE_NAME} support. "
    "How can I help with your order today?",
)


def tts_configured() -> bool:
    """True when a Cartesia API key is present."""
    return bool(CARTESIA_API_KEY)
