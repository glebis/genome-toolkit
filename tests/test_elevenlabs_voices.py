"""ElevenLabs retires its Default voices on 2026-12-31; none may reach the API."""
import asyncio

import httpx
import pytest

from backend.app.tts import elevenlabs
from backend.app.tts.elevenlabs import DEFAULT_VOICE, ElevenLabsProvider, _RETIRED_VOICES


def _requested_voice(monkeypatch, *args):
    urls = []

    def handler(request):
        urls.append(request.url.path)
        return httpx.Response(200, content=b"mp3")

    real_client = httpx.AsyncClient
    with monkeypatch.context() as patch:
        patch.setattr(httpx, "AsyncClient", lambda: real_client(transport=httpx.MockTransport(handler)))
        patch.setattr(elevenlabs, "_get_api_key", lambda: "test-key")
        result = asyncio.run(ElevenLabsProvider().synthesize("Hi", *args))
    assert result.audio == b"mp3"
    return urls[0].rsplit("/", 1)[1]


def test_listed_voices_are_current():
    ids = [v["id"] for v in ElevenLabsProvider().voices()]
    assert DEFAULT_VOICE in ids
    assert len(set(ids)) == len(ids)
    assert not set(ids) & set(_RETIRED_VOICES)
    assert set(_RETIRED_VOICES.values()) <= set(ids)


@pytest.mark.parametrize("old, new", _RETIRED_VOICES.items())
def test_saved_retired_voice_uses_its_replacement(monkeypatch, old, new):
    assert _requested_voice(monkeypatch, old) == new


def test_other_voices_pass_through_and_empty_uses_default(monkeypatch):
    assert _requested_voice(monkeypatch, "custom-voice") == "custom-voice"
    assert _requested_voice(monkeypatch, "") == DEFAULT_VOICE
