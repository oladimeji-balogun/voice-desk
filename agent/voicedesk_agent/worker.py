"""VoiceDesk LiveKit agent worker.

Milestone 4 — STT + TTS with VAD turn-taking and barge-in:
Registers with the LiveKit server under an explicit agent name, joins the
dispatched room, and runs a full listen/speak loop via the LiveKit Agents
`AgentSession`:
  - Deepgram streaming STT transcribes the customer's speech.
  - Interim + final transcripts are logged and forwarded to the widget over the
    `lk.transcription` text stream.
  - Cartesia streaming TTS lets the agent speak back into the room. On connect
    the agent speaks a greeting; after each final user transcript it speaks a
    short acknowledgement that echoes what it heard.
  - Silero-VAD-based turn-taking decides when the customer's turn is complete
    (configurable end-of-turn silence), and barge-in lets the customer talk
    over the agent — cancelling its speech and re-listening.

There is no LLM yet — the spoken responses are a deterministic placeholder to
prove the audio path end to end. Real generated responses arrive with the
reasoning layer in Milestone 5.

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
from livekit.agents.voice.events import AgentStateChangedEvent, UserInputTranscribedEvent
from livekit.plugins import cartesia, deepgram, silero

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


def _build_tts() -> cartesia.TTS:
    """Construct the Cartesia streaming TTS with the persona voice."""
    return cartesia.TTS(
        model=config.TTS_MODEL,
        voice=config.TTS_VOICE,
        language=config.TTS_LANGUAGE,
        api_key=config.CARTESIA_API_KEY,
    )


def _placeholder_reply(user_text: str) -> str:
    """A deterministic stand-in for the LLM (Milestone 5).

    Keeps the response short and speech-friendly, and echoes what was heard so
    the round trip is obviously working during development.
    """
    cleaned = user_text.strip()
    if not cleaned:
        return "Sorry, I didn't catch that. Could you say it again?"
    return f"You said: {cleaned}. I can't fully help with that yet, but I'm listening."


async def entrypoint(ctx: JobContext) -> None:
    """Job entrypoint: connect, run the STT + TTS AgentSession, greet, and echo."""
    logger.info("Agent job starting for room: %s", ctx.room.name)

    if not config.stt_configured():
        logger.error(
            "DEEPGRAM_API_KEY is not set. The STT pipeline cannot run. "
            "Set it in the repo-root .env and restart the worker."
        )
        await ctx.connect()
        return

    has_tts = config.tts_configured()
    if not has_tts:
        logger.warning(
            "CARTESIA_API_KEY is not set. The agent will transcribe but cannot speak. "
            "Set it in the repo-root .env for full TTS support."
        )

    session: AgentSession = AgentSession(
        stt=_build_stt(),
        tts=_build_tts() if has_tts else None,
        vad=silero.VAD.load(),
        # Turn-taking + barge-in (Milestone 4). VAD-based end-of-turn detection
        # using the Silero VAD above; interruptions let the customer talk over
        # the agent, which cancels the agent's speech and re-listens.
        turn_handling={
            "turn_detection": "vad",
            "endpointing": {
                "min_delay": config.TURN_ENDPOINTING_DELAY,
                "max_delay": config.TURN_MAX_DELAY,
            },
            "interruption": {
                "enabled": config.INTERRUPTIONS_ENABLED,
                "min_duration": config.MIN_INTERRUPTION_DURATION,
            },
        },
    )

    @session.on("user_input_transcribed")
    def _on_transcript(ev: UserInputTranscribedEvent) -> None:
        if ev.is_final:
            logger.info("FINAL   [%s]: %s", ev.speaker_id or "user", ev.transcript)
            if has_tts:
                reply = _placeholder_reply(ev.transcript)
                logger.info("REPLY: %s", reply)
                # Interruptible by default now that barge-in is enabled at the
                # session level — if the customer speaks over this, it cancels.
                session.say(reply)
        else:
            logger.debug("interim [%s]: %s", ev.speaker_id or "user", ev.transcript)

    @session.on("agent_state_changed")
    def _on_agent_state(ev: AgentStateChangedEvent) -> None:
        # idle -> initializing -> listening -> thinking -> speaking. A jump from
        # speaking back to listening mid-reply indicates a successful barge-in.
        logger.info("agent state: %s -> %s", ev.old_state, ev.new_state)

    agent = Agent(instructions=AGENT_INSTRUCTIONS)

    await ctx.connect()
    logger.info(
        "Connected to room %s as %s; starting session (STT%s)",
        ctx.room.name,
        ctx.room.local_participant.identity,
        " + TTS" if has_tts else " only",
    )

    await session.start(
        agent,
        room=ctx.room,
        room_input_options=RoomInputOptions(audio_enabled=True),
        room_output_options=RoomOutputOptions(
            transcription_enabled=True,
            # When TTS is active, sync transcripts to speech timing so the
            # widget transcript matches the audible playback cadence.
            sync_transcription=has_tts,
            audio_enabled=has_tts,
        ),
    )
    logger.info("Session started for room %s", ctx.room.name)

    # Speak the greeting after the session is live so the customer hears it
    # the moment they join. Without TTS this is a no-op.
    if has_tts:
        logger.info("Speaking greeting: %s", config.GREETING)
        await session.say(config.GREETING)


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
