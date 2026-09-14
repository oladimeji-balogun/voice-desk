# VoiceDesk Agent Worker

LiveKit Agents worker process. Registers with the LiveKit server under an
explicit `agent_name` and accepts per-room job dispatches from the backend.

**Milestone 2 scope:** the worker joins the dispatched room and runs a Deepgram
streaming speech-to-text pipeline via LiveKit Agents' `AgentSession`. Interim
and final transcripts are logged in the worker console and forwarded to the
browser widget over the `lk.transcription` text stream. No LLM or TTS yet —
those arrive in Milestones 3+.

## Setup

```bash
cd agent
uv sync              # includes Deepgram STT + Silero VAD (core deps)
# LLM/TTS plugins for later milestones:
# uv sync --extra ai
```

Populate the repo-root `.env` with:

- `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`
- `DEEPGRAM_API_KEY` (required for transcription; get one at https://deepgram.com)

`AGENT_NAME` must match the backend's `AGENT_NAME` (default `voicedesk-agent`).
Optional: `STT_MODEL` (default `nova-3`), `STT_LANGUAGE` (default `en-US`).

## Run

```bash
# connect to LiveKit and wait for dispatched jobs
uv run python -m voicedesk_agent.worker start
```

The `start` subcommand is provided by the LiveKit Agents CLI. Speak into the
widget and watch final transcripts print as `FINAL [...]: <text>` in the logs
(set the log level to DEBUG to also see interim results).

Without `DEEPGRAM_API_KEY` the worker logs a clear error, connects, and produces
no transcripts rather than crashing.
