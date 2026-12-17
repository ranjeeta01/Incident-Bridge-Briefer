from pydantic import BaseModel, Field


class AlertWebhook(BaseModel):
    alertname: str = Field(..., min_length=1, examples=["HighCheckoutLatency"])
    severity: str = Field(..., examples=["sev1", "critical"])
    service: str = Field(..., examples=["payments-api"])
    environment: str = Field(default="prod")
    summary: str = Field(..., min_length=1)
    commander: str | None = None
    bridge_channel: str | None = None


class BriefingResult(BaseModel):
    status: str  # "audio_generated" | "fallback_text"
    briefing_text: str
    audio_path: str | None = None
    ttfb_ms: float | None = None
    total_ms: float | None = None
    fallback_reason: str | None = None