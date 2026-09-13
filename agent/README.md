# VoiceDesk Agent Worker

LiveKit Agents worker process. Registers with the LiveKit server under an
explicit `agent_name` and accepts per-room job dispatches from the backend.

**Milestone 1 scope:** the worker joins the dispatched room, plays a short
greeting tone into the room to prove agent→browser audio flow, then idles.
No STT/TTS/LLM yet — those arrive in Milestone 2+.

## Setup

```bash
cd agent
uv sync            # M1 deps only
# later milestones:
# uv sync --extra ai
```

Populate the repo-root `.env` with `LIVEKIT_URL`, `LIVEKIT_API_KEY`,
`LIVEKIT_API_SECRET`. `AGENT_NAME` must match the backend's `AGENT_NAME`
(default `voicedesk-agent`).

## Run

```bash
# connect to LiveKit and wait for dispatched jobs
uv run python -m voicedesk_agent.worker start
```

The `start` subcommand is provided by the LiveKit Agents CLI.
