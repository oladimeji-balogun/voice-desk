// Shared frontend types.

// Widget UI states (spec section 6.2).
export type WidgetState =
  | "idle"
  | "connecting"
  | "listening" // connected; either party may be speaking
  | "error"
  | "ended";

// Response shape from the backend POST /api/voice/session.
export interface SessionResponse {
  session_id: string;
  room_name: string;
  participant_identity: string;
  token: string;
  livekit_url: string;
  expires_at: string;
}

// Who is currently speaking, for the turn indicator.
export type Speaker = "none" | "user" | "agent";
