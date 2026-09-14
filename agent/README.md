# VoiceDesk Agent Worker

LiveKit Agents worker process. Registers with the LiveKit server under an
explicit `agent_name` and accepts per-room job dispatches from the backend.

**Milestone 3 scope:** the worker runs a full listen/speak loop via LiveKit
Agents' `AgentSession`:

- Deepgram streaming STT transcribes the customer (Milestone 2). Interim and
  final transcripts are logged and forwarded to the widget over the
  `lk.transcription` text stream.
- Cartesia streaming TTS lets the agent speak back (Milestone 3). It greets the
  caller on connect and, after each final transcript, speaks a short placeholder
  acknowledgement that echoes what it heard.

There is no LLM yet — the spoken replies are a deterministic stand-in to prove
the audio-out path. Real generated responses arrive with the reasoning layer in
Milestone 5; barge-in/turn-taking is refined in Milestone 4.

## Setup

```bash
cd agent
uv sync --extra ai   # STT + VAD (core) plus TTS/LLM plugins
```

The Deepgram (STT) and Silero (VAD) plugins are core dependencies. The Cartesia
(TTS) and OpenAI (LLM) plugins live in the `ai` extra, so from Milestone 3
onward run `uv sync --extra ai`.

Populate the repo-root `.env` with:

- `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`
- `DEEPGRAM_API_KEY` — speech-to-text (https://deepgram.com)
- `CARTESIA_API_KEY` — text-to-speech (https://cartesia.ai)

`AGENT_NAME` must match the backend's `AGENT_NAME` (default `voicedesk-agent`).
Optional tuning: `STT_MODEL` (default `nova-3`), `STT_LANGUAGE` (`en-US`),
`TTS_MODEL` (`sonic-3`), `TTS_VOICE`, `TTS_LANGUAGE` (`en`), and the persona vars
`AGENT_PERSONA_NAME`, `STORE_NAME`, `AGENT_GREETING`.

## Run

```bash
# connect to LiveKit and wait for dispatched jobs
uv run python -m voicedesk_agent.worker start
```

The `start` subcommand is provided by the LiveKit Agents CLI. On a call the
agent greets the caller, then for each final transcript logs `FINAL [...]:
<text>` and `REPLY: <text>` and speaks the reply (DEBUG level also shows interim
transcripts).

Graceful degradation:

- Without `DEEPGRAM_API_KEY` the worker logs an error, connects, and produces no
  transcripts rather than crashing.
- Without `CARTESIA_API_KEY` the worker logs a warning and runs STT-only (it
  transcribes but does not speak).
