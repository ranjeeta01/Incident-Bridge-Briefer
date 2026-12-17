from app.tts import VoiceBriefer


def test_missing_api_key_uses_text_fallback(monkeypatch, tmp_path):
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    briefer = VoiceBriefer(out_dir=str(tmp_path))

    result = briefer.generate_with_fallback("Test briefing")

    assert result == {
        "status": "fallback_text",
        "fallback_reason": "RuntimeError",
    }
