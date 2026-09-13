// VoiceWidget — the embeddable support call UI.

import { useVoiceSession } from "./useVoiceSession";
import type { Speaker, WidgetState } from "./types";

function StatusLine({ state, speaker }: { state: WidgetState; speaker: Speaker }) {
  const text: Record<WidgetState, string> = {
    idle: "Talk to support",
    connecting: "Connecting…",
    listening:
      speaker === "agent"
        ? "Agent is speaking…"
        : speaker === "user"
          ? "Listening…"
          : "Connected — go ahead and speak",
    error: "Something went wrong",
    ended: "Call ended",
  };
  return <p className="vd-status">{text[state]}</p>;
}

function Orb({ state, speaker }: { state: WidgetState; speaker: Speaker }) {
  const cls = [
    "vd-orb",
    state === "connecting" ? "vd-orb--connecting" : "",
    state === "listening" && speaker === "user" ? "vd-orb--user" : "",
    state === "listening" && speaker === "agent" ? "vd-orb--agent" : "",
    state === "error" ? "vd-orb--error" : "",
  ]
    .filter(Boolean)
    .join(" ");
  return (
    <div className={cls} aria-hidden="true">
      <span className="vd-orb__pulse" />
      <span className="vd-orb__mic">🎙️</span>
    </div>
  );
}

export function VoiceWidget() {
  const {
    state,
    speaker,
    errorMessage,
    micMuted,
    needsAudioUnlock,
    start,
    hangUp,
    toggleMic,
    unlockAudio,
    reset,
  } = useVoiceSession();

  const inCall = state === "listening" || state === "connecting";

  return (
    <div className="vd-card" role="region" aria-label="Voice support">
      <div className="vd-header">
        <span className="vd-brand">VoiceDesk</span>
        <span className="vd-sub">Order support</span>
      </div>

      <Orb state={state} speaker={speaker} />
      <StatusLine state={state} speaker={speaker} />

      {state === "error" && errorMessage && (
        <p className="vd-error" role="alert">
          {errorMessage}
        </p>
      )}

      {needsAudioUnlock && inCall && (
        <button className="vd-btn vd-btn--ghost" onClick={unlockAudio}>
          Tap to enable audio
        </button>
      )}

      <div className="vd-actions">
        {state === "idle" && (
          <button className="vd-btn vd-btn--primary" onClick={() => void start()}>
            Start call
          </button>
        )}

        {state === "connecting" && (
          <button className="vd-btn vd-btn--danger" onClick={() => void hangUp()}>
            Cancel
          </button>
        )}

        {state === "listening" && (
          <>
            <button
              className={`vd-btn ${micMuted ? "vd-btn--ghost" : "vd-btn--secondary"}`}
              onClick={toggleMic}
              aria-pressed={micMuted}
            >
              {micMuted ? "Unmute" : "Mute"}
            </button>
            <button className="vd-btn vd-btn--danger" onClick={() => void hangUp()}>
              Hang up
            </button>
          </>
        )}

        {(state === "ended" || state === "error") && (
          <button className="vd-btn vd-btn--primary" onClick={reset}>
            {state === "error" ? "Try again" : "New call"}
          </button>
        )}
      </div>

      <p className="vd-hint">
        {state === "idle"
          ? "Ask about an order, a return, or a product."
          : "You can interrupt the agent at any time."}
      </p>
    </div>
  );
}
