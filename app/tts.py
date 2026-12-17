import os
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from pathlib import Path
from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs
from prometheus_client import Counter, Histogram

TTS_REQUESTS = Counter("tts_briefings_total", "Briefing outcomes", ["outcome"])
TTS_TTFB = Histogram("tts_ttfb_seconds", "Time to first audio chunk in seconds")

_EXECUTOR = ThreadPoolExecutor(max_workers=4)

class VoiceBriefer:
    def __init__(
        self,
        api_key: str | None = None,
        voice_id: str = "JBFqnCBsd6RMkjVDRZzb",
        model_id: str = "eleven_flash_v2_5",
        timeout_seconds: float = 4.0,
        out_dir: str = "artifacts",
    ):
        self.api_key = api_key or os.getenv("ELEVENLABS_API_KEY", "")
        self.voice_id = voice_id
        self.model_id = model_id
        self.timeout_seconds = timeout_seconds
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.client = ElevenLabs(api_key=self.api_key) if self.api_key else None

    def _synthesize(self, text: str) -> tuple[str, float, float]:
        if not self.client:
            raise RuntimeError("ELEVENLABS_API_KEY missing")

        start = time.perf_counter()
        ttfb: float | None = None
        stream = self.client.text_to_speech.convert(
            voice_id=self.voice_id,
            output_format="mp3_44100_128",
            text=text,
            model_id=self.model_id,
            voice_settings=VoiceSettings(stability=0.5, similarity_boost=0.75),
        )

        out_path = self.out_dir / f"briefing-{uuid.uuid4().hex[:8]}.mp3"
        with out_path.open("wb") as f:
            for chunk in stream:
                if chunk:
                    if ttfb is None:
                        ttfb = time.perf_counter() - start
                    f.write(chunk)

        total = time.perf_counter() - start
        return str(out_path), (ttfb or total), total

    def generate_with_fallback(self, text: str) -> dict:
        fut = _EXECUTOR.submit(self._synthesize, text)
        try:
            path, ttfb_s, total_s = fut.result(timeout=self.timeout_seconds)
            TTS_REQUESTS.labels(outcome="success").inc()
            TTS_TTFB.observe(ttfb_s)
            return {
                "status": "audio_generated",
                "audio_path": path,
                "ttfb_ms": round(ttfb_s * 1000, 1),
                "total_ms": round(total_s * 1000, 1),
            }
        except FuturesTimeout:
            TTS_REQUESTS.labels(outcome="fallback_timeout").inc()
            return {"status": "fallback_text", "fallback_reason": "tts_timeout"}
        except Exception as exc:
            TTS_REQUESTS.labels(outcome="fallback_error").inc()
            return {"status": "fallback_text", "fallback_reason": type(exc).__name__}