"""In-memory session registry for Milestone 1.

This is intentionally simple: sessions live in process memory only. Milestone 7
replaces this with a Postgres-backed `sessions` table (see spec section 5.2).
"""

from __future__ import annotations

import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Session:
    session_id: str
    room_name: str
    participant_identity: str
    started_at: datetime
    ended_at: datetime | None = field(default=None)

    @property
    def is_active(self) -> bool:
        return self.ended_at is None


class SessionStore:
    """Thread-safe in-memory store of active voice sessions."""

    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}
        self._lock = threading.Lock()

    def create(self, customer_name: str | None = None) -> Session:
        session_id = str(uuid.uuid4())
        room_name = f"support-{session_id}"
        # Participant identity is derived per session and is not customer-identifying.
        identity = f"customer-{session_id[:8]}"
        session = Session(
            session_id=session_id,
            room_name=room_name,
            participant_identity=identity,
            started_at=datetime.now(timezone.utc),
        )
        with self._lock:
            self._sessions[session_id] = session
        return session

    def get(self, session_id: str) -> Session | None:
        with self._lock:
            return self._sessions.get(session_id)

    def end(self, session_id: str) -> bool:
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None or not session.is_active:
                return False
            session.ended_at = datetime.now(timezone.utc)
            return True


# Module-level singleton used by the API layer.
store = SessionStore()
