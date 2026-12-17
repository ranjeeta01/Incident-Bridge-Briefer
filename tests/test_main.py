from fastapi.testclient import TestClient

import app.main as main


client = TestClient(main.app)


def test_healthz():
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_metrics():
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "tts_briefings_total" in response.text


def test_webhook_with_mocked_tts(monkeypatch):
    class FakeBriefer:
        def generate_with_fallback(self, text):
            assert text.startswith("SEV1 incident on payments-api")
            return {
                "status": "audio_generated",
                "audio_path": "artifacts/test.mp3",
                "ttfb_ms": 123.4,
                "total_ms": 456.7,
            }

    monkeypatch.setattr(main, "briefer", FakeBriefer())

    response = client.post(
        "/webhook/alert",
        json={
            "alertname": "HighCheckoutLatency",
            "severity": "sev1",
            "service": "payments-api",
            "environment": "prod",
            "summary": "Checkout latency exceeded 5 seconds",
            "commander": "Alex",
            "bridge_channel": "#incident-payments",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "audio_generated"
    assert body["briefing_text"].startswith("SEV1 incident")
    assert body["audio_path"] == "artifacts/test.mp3"


def test_webhook_text_fallback(monkeypatch):
    class FakeBriefer:
        def generate_with_fallback(self, text):
            return {
                "status": "fallback_text",
                "fallback_reason": "ELEVENLABS_API_KEY missing",
            }

    monkeypatch.setattr(main, "briefer", FakeBriefer())

    response = client.post(
        "/webhook/alert",
        json={
            "alertname": "DiskFull",
            "severity": "critical",
            "service": "api",
            "summary": "Disk usage is high",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "fallback_text"
    assert body["fallback_reason"] == "ELEVENLABS_API_KEY missing"
    assert body["audio_path"] is None


def test_webhook_rejects_invalid_payload():
    response = client.post(
        "/webhook/alert",
        json={
            "severity": "sev1",
            "service": "payments-api",
            "summary": "Checkout latency exceeded 5 seconds",
        },
    )

    assert response.status_code == 422
