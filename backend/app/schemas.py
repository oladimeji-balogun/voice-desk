"""Pydantic request/response models for the API."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class CreateSessionRequest(BaseModel):
    """Optional hints the widget may send when starting a call."""

    # An optional display name for the customer participant. Not PII-sensitive;
    # defaults to a generic label when omitted.
    customer_name: str | None = Field(default=None, max_length=80)


class CreateSessionResponse(BaseModel):
    """Everything the widget needs to join the LiveKit room."""

    session_id: str
    room_name: str
    participant_identity: str
    token: str
    livekit_url: str
    expires_at: datetime


class HealthResponse(BaseModel):
    status: str
    livekit_configured: bool


class SessionEndedResponse(BaseModel):
    session_id: str
    ended: bool
