"""VoiceDesk LiveKit agent worker.

Milestone 2 — STT pipeline:
Registers with the LiveKit server under an explicit agent name, joins the
dispatched room, and runs a Deepgram streaming speech-to-text pipeline via the
LiveKit Agents `AgentSession`. Interim + final transcripts are:
  - logged in the worker console, and
  - forwarded to the browser widget over the `lk.transcription` text stream
    (handled automatically by AgentSession when transcription output is enabled).

There is no LLM or TTS yet — the agent listens and transcribes only. Those
pipelines arrive in Milestones 3+. The `entrypoint` structure here (connect ->
start session -> react to transcripts) is the foundation for the full
conversation loop.

Run:
    uv run python -m voicedesk_agent.worker start
"""

from __future__ import annotations

import logging

from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    RoomInputOptions,
    RoomOutputOptions,
    WorkerOptions,
    cli,
)
from livekit.agents.voice.events import UserInputTranscribedEvent
from livekit.plugins import deepgram, silero

from . import config

logger = logging.getLogger("voicedesk.agent")


# The agent's static instructions. With no LLM wired yet these are unused for
# generation, but they document the persona and are ready for Milestone 5.
AGENT_INSTRUCTIONS = (
    f"You are {config.AGENT_PERSONA_NAME}, a friendly voice support agent for "
    f"{config.STORE_NAME}. You help customers with order status, returns, and "
    "product questions. Keep replies short and natural for speech."
)


def _build_stt() -> deepgram.STT:
    """Construct the Deepgram streaming STT.

    The Deepgram plugin reads DEEPGRAM_API_KEY from the environment when an
    api_key isn't passed explicitly. We pass it through config so the same
    .env-loading path is used everywhere.
    """
    return deepgram.STT(
        model=config.STT_MODEL,
        language=config.STT_LANGUAGE,
        interim_results=True,
        api_key=config.DEEPGRAM_API_KEY,
    )


async def entrypoint(ctx: JobContext) -> None:
    """Job entrypoint: connect, then run an STT-only AgentSession."""
    logger.info("Agent job starting for room: %s", ctx.room.name)

    if not config.stt_configured():
        # Fail loud and clear rather than silently producing no transcripts.
        logger.error(
            "DEEPGRAM_API_KEY is not set. The STT pipeline cannot run. "
            "Set it in the repo-root .env and restart the worker."
        )
        # Still connect so the room isn't left hanging; the widget will simply
        # receive no transcripts.
        await ctx.connect()
        return

    session: AgentSession = AgentSession(
        stt=_build_stt(),
        vad=silero.VAD.load(),
    )

    @session.on("user_input_transcribed")
    def _on_transcript(ev: UserInputTranscribedEvent) -> None:
        # Interim transcripts arrive rapidly as the user speaks; finals are the
        # settled result for a turn. We log both, at different levels.
        if ev.is_final:
            logger.info("FINAL   [%s]: %s", ev.speaker_id or "user", ev.transcript)
        else:
            logger.debug("interim [%s]: %s", ev.speaker_id or "user", ev.transcript)

    agent = Agent(instructions=AGENT_INSTRUCTIONS)

    await ctx.connect()
    logger.info(
        "Connected to room %s as %s; starting STT session",
        ctx.room.name,
        ctx.room.local_participant.identity,
    )

    await session.start(
        agent,
        room=ctx.room,
        # Subscribe to the customer's microphone audio.
        room_input_options=RoomInputOptions(audio_enabled=True),
        # Forward transcripts to the client over the lk.transcription text stream.
        room_output_options=RoomOutputOptions(
            transcription_enabled=True,
            # No TTS yet, so nothing to sync speech to; deliver transcripts
            # as soon as they're available for a responsive live caption.
            sync_transcription=False,
            audio_enabled=False,
        ),
    )
    logger.info("STT session started for room %s", ctx.room.name)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    # agent_name set => explicit dispatch: jobs arrive only via the backend's
    # create_dispatch call, never auto-dispatched to every room.
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            agent_name=config.AGENT_NAME,
        )
    )


if __name__ == "__main__":
    main()
