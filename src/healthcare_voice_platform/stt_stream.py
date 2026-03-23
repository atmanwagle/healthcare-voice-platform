from __future__ import annotations

from typing import Iterator


def stream_partial_transcripts() -> Iterator[str]:
    """Placeholder for future streaming STT integration.

    OpenAI Whisper is request-based today. This interface allows plugging in
    real-time partial-transcript providers (e.g., Deepgram, AssemblyAI) or a
    local VAD + chunk loop.
    """
    yield from ()
