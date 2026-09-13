# VoiceDesk Widget

React + Vite embeddable voice support widget. Connects to the FastAPI backend
for a LiveKit token, joins the room, publishes the microphone, and plays the
agent's audio.

## Setup

```bash
cd frontend
npm install
```

Create `frontend/.env.local` (or set the var in your shell) if your backend is
not on the default:

```
VITE_BACKEND_URL=http://localhost:8000
```

## Run

```bash
npm run dev     # http://localhost:5173
```

The backend (`uvicorn`) and the agent worker must be running, and LiveKit
credentials configured, for a full call to connect.

## Build

```bash
npm run build   # type-checks then produces dist/
```
