# VoiceDesk — Real-Time Voice Support Agent

Production-grade, real-time voice AI customer support agent for e-commerce order
support. Customers speak to a browser widget about order status, returns, and
product questions and get spoken, context-grounded answers in real time, powered
by [LiveKit](https://livekit.io) for audio transport and turn-taking.

See [`voicedesk-spec.md`](./voicedesk-spec.md) for the full technical spec.

> **Status: Milestone 4 — VAD, turn-taking & barge-in.**
> On top of the Milestone 1–3 foundation (token issuance, room join, two-way
> audio, Deepgram STT + live transcript, Cartesia TTS), the agent now uses
> VAD-based turn detection to decide when the customer has finished speaking,
> and supports barge-in: the customer can talk over the agent, which cancels its
> speech and re-listens. There is no LLM yet — real generated responses arrive
> with the reasoning layer in Milestone 5.

## Architecture (this milestone)

```
Browser Widget  ──HTTP──►  FastAPI backend  ──dispatch──►  LiveKit server
 (React + Vite)             (token issuance)                     ▲
      │  ▲                                                        │
      │  ├── transcripts (lk.transcription text stream) ──────┐  │
      │  └── agent speech (WebRTC audio, Cartesia TTS) ───────┤  │
      └──────────────── WebRTC (mic audio) ───────────────────┼──┤
                                                              │  │
                        Agent worker (livekit-agents)  ──join─┘──┘
                        AgentSession: Deepgram STT + Silero VAD + Cartesia TTS
                        + VAD turn-taking & barge-in
```

## Project layout

| Path        | What it is                                                                |
| ----------- | ------------------------------------------------------------------------- |
| `backend/`  | FastAPI service — LiveKit token issuance, session lifecycle                |
| `agent/`    | LiveKit Agents worker — Deepgram STT + Cartesia TTS listen/speak loop      |
| `frontend/` | React + Vite embeddable voice widget with live transcript panel           |
| `.env.example` | Shared environment template (copy to `.env`)                           |

## Prerequisites

- **Python** ≥ 3.11 and [`uv`](https://docs.astral.sh/uv/)
- **Node.js** ≥ 18 and npm
- A **LiveKit** project — [LiveKit Cloud](https://cloud.livekit.io) (free tier is
  fine) or a self-hosted server. You need `LIVEKIT_URL`, `LIVEKIT_API_KEY`, and
  `LIVEKIT_API_SECRET`.
- A **Deepgram** API key (`DEEPGRAM_API_KEY`) for speech-to-text —
  [deepgram.com](https://deepgram.com).
- A **Cartesia** API key (`CARTESIA_API_KEY`) for text-to-speech —
  [cartesia.ai](https://cartesia.ai).

> The OpenAI key is listed in `.env.example` for the reasoning layer (Milestone
> 5). It is **not** required for Milestone 3.

## Setup

1. **Environment**

   ```bash
   cp .env.example .env
   # edit .env and fill in LIVEKIT_URL / LIVEKIT_API_KEY / LIVEKIT_API_SECRET
   ```

2. **Backend**

   ```bash
   cd backend
   uv sync --extra dev
   ```

3. **Agent worker**

   ```bash
   cd agent
   uv sync
   ```

4. **Frontend**

   ```bash
   cd frontend
   npm install
   ```

## Running (three terminals)

```bash
# 1) Backend  (http://localhost:8000)
cd backend && uv run uvicorn app.main:app --reload --port 8000

# 2) Agent worker  (registers with LiveKit, waits for dispatches)
cd agent && uv run python -m voicedesk_agent.worker start

# 3) Widget  (http://localhost:5173)
cd frontend && npm run dev
```

Open http://localhost:5173, click **Start call**, and allow microphone access.
The agent joins the room and plays a short two-note chime — that's the
agent→browser audio path confirmed. Your mic audio flows to the agent (visible in
the worker logs as a subscribed audio track).

## Verifying without a browser

```bash
# backend health (no LiveKit creds needed)
curl -s localhost:8000/api/health
# -> {"status":"ok","livekit_configured":true|false}

# create a session (needs LiveKit creds in .env)
curl -s -X POST localhost:8000/api/voice/session \
  -H 'content-type: application/json' -d '{"customer_name":"Ada"}'
# -> { session_id, room_name, participant_identity, token, livekit_url, expires_at }
```

Interactive API docs: http://localhost:8000/docs

## Configuration reference

All configuration lives in the repo-root `.env` (see `.env.example`). Through
Milestone 3:

| Variable                | Purpose                                          | Required (M3) |
| ----------------------- | ------------------------------------------------ | ------------- |
| `LIVEKIT_URL`           | LiveKit server ws/wss URL                        | yes           |
| `LIVEKIT_API_KEY`       | LiveKit API key                                  | yes           |
| `LIVEKIT_API_SECRET`    | LiveKit API secret                               | yes           |
| `DEEPGRAM_API_KEY`      | Deepgram streaming STT key                       | yes           |
| `CARTESIA_API_KEY`      | Cartesia streaming TTS key                       | yes           |
| `STT_MODEL`             | Deepgram model (default `nova-3`)                | no            |
| `STT_LANGUAGE`          | STT language (default `en-US`)                   | no            |
| `TTS_MODEL`             | Cartesia model (default `sonic-3`)               | no            |
| `TTS_VOICE`             | Cartesia voice id                                | no            |
| `TTS_LANGUAGE`          | TTS language (default `en`)                      | no            |
| `AGENT_GREETING`        | Spoken greeting on connect                       | no            |
| `TURN_ENDPOINTING_DELAY`| End-of-turn silence in seconds (default `0.7`)   | no            |
| `TURN_MAX_DELAY`        | Max turn wait in seconds (default `3.0`)         | no            |
| `INTERRUPTIONS_ENABLED` | Allow barge-in (default `true`)                  | no            |
| `MIN_INTERRUPTION_DURATION` | Min speech (s) to interrupt (default `0.5`)  | no            |
| `TOKEN_TTL_SECONDS`     | Access-token lifetime (default 600)              | no            |
| `AGENT_NAME`            | Agent worker name for explicit dispatch          | no            |
| `BACKEND_CORS_ORIGINS`  | Comma-separated allowed widget origins           | no            |
| `VITE_BACKEND_URL`      | Backend URL the widget calls                     | no            |

`AGENT_NAME` must match between backend and agent (default `voicedesk-agent`) so
explicit dispatch targets the right worker.

## Roadmap

Milestones 1–4 are complete. Next up (per the spec):

- [x] 1. LiveKit fundamentals (token issuance, room join, two-way audio)
- [x] 2. STT pipeline (Deepgram streaming) + live transcript in the widget
- [x] 3. TTS pipeline (Cartesia streaming) — agent greets and echoes (no LLM yet)
- [x] 4. VAD & turn-taking + barge-in (VAD end-of-turn detection, interruptions)
- [ ] 5. Reasoning layer (LangGraph tool-calling + RAG over policy docs)
- [ ] 6. End-to-end grounded conversation loop
- [ ] 7. Production hardening (auth, rate limiting, observability, Postgres, Docker Compose)
