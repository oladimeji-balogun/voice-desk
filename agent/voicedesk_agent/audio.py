"""Synthetic audio helpers for the Milestone 1 audio-flow proof.

Generates a short, pleasant two-note chime so the browser participant can
audibly confirm that agent→room audio is flowing, without any TTS provider.
Replaced by real streaming TTS in Milestone 3.
"""

from __future__ import annotations

import numpy as np

SAMPLE_RATE = 48_000
NUM_CHANNELS = 1
# 10 ms frames (matches common WebRTC framing; keeps capture_frame calls small).
SAMPLES_PER_FRAME = SAMPLE_RATE // 100


def _tone(freq_hz: float, duration_s: float, amplitude: float = 0.25) -> np.ndarray:
    """Return an int16 mono PCM buffer for a sine tone with short fade in/out."""
    n = int(SAMPLE_RATE * duration_s)
    t = np.linspace(0.0, duration_s, n, endpoint=False)
    wave = np.sin(2.0 * np.pi * freq_hz * t)

    # Apply a short linear fade to avoid clicks at edges.
    fade = min(int(SAMPLE_RATE * 0.01), n // 2)
    if fade > 0:
        env = np.ones(n)
        env[:fade] = np.linspace(0.0, 1.0, fade)
        env[-fade:] = np.linspace(1.0, 0.0, fade)
        wave *= env

    pcm = (wave * amplitude * np.iinfo(np.int16).max).astype(np.int16)
    return pcm


def greeting_pcm() -> np.ndarray:
    """A two-note ascending chime (A4 -> E5) as a single int16 PCM buffer."""
    return np.concatenate([_tone(440.0, 0.18), _tone(659.25, 0.28)])


def iter_frames(pcm: np.ndarray):
    """Yield fixed-size int16 frames, zero-padding the final partial frame."""
    for start in range(0, len(pcm), SAMPLES_PER_FRAME):
        chunk = pcm[start : start + SAMPLES_PER_FRAME]
        if len(chunk) < SAMPLES_PER_FRAME:
            chunk = np.pad(chunk, (0, SAMPLES_PER_FRAME - len(chunk)))
        yield chunk
