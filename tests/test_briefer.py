from concurrent.futures import TimeoutError

import app.tts as tts_module
from app.tts import VoiceBriefer


class TimedOutFuture:
    def result(self, timeout):
        raise TimeoutError


class ElevenLabs429Error(Exception):
    status_code = 429


class FailedFuture:
    def __init__(self, error):
        self.error = error

    def result(self, timeout):
        raise self.error


def test_voice_briefer_timeout_falls_back_to_text(monkeypatch, tmp_path):
    monkeypatch.setattr(
        tts_module,
        "_EXECUTOR",
        type("ExecutorStub", (), {"submit": lambda *args: TimedOutFuture()})(),
    )
    briefer = VoiceBriefer(api_key="test-key", out_dir=str(tmp_path))

    result = briefer.generate_with_fallback("Test briefing")

    assert result == {
        "status": "fallback_text",
        "fallback_reason": "tts_timeout",
    }


def test_voice_briefer_429_error_falls_back_to_text(monkeypatch, tmp_path):
    executor = type(
        "ExecutorStub",
        (),
        {"submit": lambda *args: FailedFuture(ElevenLabs429Error("rate limited"))},
    )()
    monkeypatch.setattr(tts_module, "_EXECUTOR", executor)
    briefer = VoiceBriefer(api_key="test-key", out_dir=str(tmp_path))

    result = briefer.generate_with_fallback("Test briefing")

    assert result["status"] == "fallback_text"
    assert result["fallback_reason"] == "ElevenLabs429Error"
