"""VoiceDesk LiveKit agent worker (Milestone 1).

Registers with the LiveKit server under an explicit agent name and accepts
per-room job dispatches from the backend. On joining a room it plays a short
greeting chime into the room to prove agent->browser audio flow, then idles
until the room closes.

STT / TTS / VAD / reasoning are added in later milestones. The structure here
(entrypoint that connects, publishes audio, and reacts to participants) is the
foundation those milestones build on.

Run:
    uv run python -m voicedesk_agent.worker start
"""

from __future__ import annotations

import asyncio
import logging

from livekit import rtc
from livekit.agents import JobContext, WorkerOptions, cli

from . import audio
from .config import AGENT_NAME, AGENT_PERSONA_NAME, STORE_NAME

logger = logging.getLogger("voicedesk.agent")


async def _publish_greeting(ctx: JobContext) -> None:
    """Publish a mono audio track and play the greeting chime into the room."""
    source = rtc.AudioSource(audio.SAMPLE_RATE, audio.NUM_CHANNELS)
    track = rtc.LocalAudioTrack.create_audio_track("agent-audio", source)

    options = rtc.TrackPublishOptions()
    options.source = rtc.TrackSource.SOURCE_MICROPHONE
    publication = await ctx.room.local_participant.publish_track(track, options)
    logger.info("Published agent audio track: %s", publication.sid)

    # Small delay so the subscriber has time to attach before the chime plays.
    await asyncio.sleep(0.5)

    pcm = audio.greeting_pcm()
    for frame_data in audio.iter_frames(pcm):
        frame = rtc.AudioFrame(
            data=frame_data.tobytes(),
            sample_rate=audio.SAMPLE_RATE,
            num_channels=audio.NUM_CHANNELS,
            samples_per_channel=audio.SAMPLES_PER_FRAME,
        )
        await source.capture_frame(frame)

    logger.info(
        "Played greeting chime as %s from %s support", AGENT_PERSONA_NAME, STORE_NAME
    )


async def entrypoint(ctx: JobContext) -> None:
    """Job entrypoint: connect to the assigned room and prove audio flow."""
    logger.info("Agent job starting for room: %s", ctx.room.name)
    await ctx.connect()
    logger.info("Connected to room %s as %s", ctx.room.name, ctx.room.local_participant.identity)

    @ctx.room.on("participant_connected")
    def _on_participant(participant: rtc.RemoteParticipant) -> None:
        logger.info("Participant joined: %s", participant.identity)

    @ctx.room.on("track_subscribed")
    def _on_track(
        track: rtc.Track,
        publication: rtc.RemoteTrackPublication,
        participant: rtc.RemoteParticipant,
    ) -> None:
        # In M1 we just log that we can hear the customer; STT wiring is M2.
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            logger.info("Subscribed to customer audio from %s", participant.identity)

    await _publish_greeting(ctx)
    # Idle until the room/job ends. Later milestones run the conversation loop here.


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
            agent_name=AGENT_NAME,
        )
    )


if __name__ == "__main__":
    main()
