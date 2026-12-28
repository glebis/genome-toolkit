"""ElevenLabs TTS provider."""
import os

from backend.app.tts.base import TTSProvider, TTSResult


DEFAULT_VOICE = "eLDc7xhWxG2FElT3kUTj"

# ElevenLabs retires its Default voices on 2026-12-31. Saved settings may still
# hold these IDs, so send them to the replacement voice.
_RETIRED_VOICES = {
    "21m00Tcm4TlvDq8ikWAM": "eLDc7xhWxG2FElT3kUTj",  # Rachel -> Janet
    "EXAVITQu4vr4xnSDxMaL": "OZ0L6eISlOejga3XjDFt",  # Sarah -> Talia
    "ErXwobaYiN019PkySvjV": "gOupLcAkjEnguROwi4oS",  # Antoni -> Darian
    "VR6AewLTigWG4xSOukaG": "8dEUmyPMdDdK91vboYih",  # Arnold -> Sawyer
    "pNInz6obpgDQGcFmaJgB": "eGSd0uV8dNQnZuEEX9lu",  # Adam -> Adam (new ID)
}


def _get_api_key() -> str:
    key = os.environ.get("ELEVENLABS_API_KEY", "")
    if not key:
        try:
            from scripts.lib.secrets import get_elevenlabs_key
            key = get_elevenlabs_key()
        except Exception:
            pass
    return key


class ElevenLabsProvider(TTSProvider):
    name = "elevenlabs"

    def is_available(self) -> bool:
        return bool(_get_api_key())

    def voices(self) -> list[dict]:
        return [
            {"id": DEFAULT_VOICE, "name": "Janet", "description": "Female, professional, neutral"},
            {"id": "OZ0L6eISlOejga3XjDFt", "name": "Talia", "description": "Female, warm, soft"},
            {"id": "gOupLcAkjEnguROwi4oS", "name": "Darian", "description": "Male, warm, storytelling"},
            {"id": "8dEUmyPMdDdK91vboYih", "name": "Sawyer", "description": "Male, storytelling"},
            {"id": "eGSd0uV8dNQnZuEEX9lu", "name": "Adam", "description": "Male, firm, dominant"},
        ]

    async def synthesize(self, text: str, voice: str = DEFAULT_VOICE, emotion: str = "") -> TTSResult:
        import httpx

        api_key = _get_api_key()
        voice = _RETIRED_VOICES.get(voice, voice) or DEFAULT_VOICE
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}"

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                url,
                headers={"xi-api-key": api_key, "Content-Type": "application/json"},
                json={
                    "text": text,
                    "model_id": "eleven_multilingual_v2",
                    "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
                },
                timeout=30,
            )
            resp.raise_for_status()

        return TTSResult(audio=resp.content, content_type="audio/mpeg")
