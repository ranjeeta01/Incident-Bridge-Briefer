from dotenv import load_dotenv
from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.briefing import format_bridge_briefing
from app.models import AlertWebhook, BriefingResult
from app.tts import VoiceBriefer

load_dotenv()
app = FastAPI(title="Incident Bridge Voice Briefer")
briefer = VoiceBriefer()


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/webhook/alert", response_model=BriefingResult)
def receive_alert(alert: AlertWebhook):
    script = format_bridge_briefing(alert)
    result = briefer.generate_with_fallback(script)
    return BriefingResult(briefing_text=script, **result)