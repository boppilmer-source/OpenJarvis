"""Microsoft Edge online text-to-speech backend."""

from __future__ import annotations

import asyncio
import logging
from typing import List

from openjarvis.core.registry import TTSRegistry
from openjarvis.speech.tts import TTSBackend, TTSResult

logger = logging.getLogger(__name__)

DEFAULT_VOICE = "en-GB-RyanNeural"


async def _generate(text: str, voice: str, rate: str) -> bytes:
    import edge_tts

    communicate = edge_tts.Communicate(
        text,
        voice,
        rate=rate,
    )

    audio = bytearray()

    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])

    return bytes(audio)


@TTSRegistry.register("edge_tts")
class EdgeTTSBackend(TTSBackend):
    backend_id = "edge_tts"

    def synthesize(
        self,
        text: str,
        *,
        voice_id: str = "",
        speed: float = 1.0,
        output_format: str = "mp3",
    ) -> TTSResult:
        voice = voice_id or DEFAULT_VOICE

        rate_percent = round((speed - 1.0) * 100)
        rate = f"{rate_percent:+d}%"

        audio = asyncio.run(_generate(text, voice, rate))

        if not audio:
            raise RuntimeError("Edge TTS returned empty audio")

        return TTSResult(
            audio=audio,
            format="mp3",
            voice_id=voice,
            sample_rate=24000,
        )

    def available_voices(self) -> List[str]:
        return [
            "en-GB-RyanNeural",
            "en-GB-ThomasNeural",
        ]

    def health(self) -> bool:
        try:
            import edge_tts
            return edge_tts is not None
        except ImportError:
            return False
