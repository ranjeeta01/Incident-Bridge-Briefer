import re
from app.models import AlertWebhook


def format_bridge_briefing(alert: AlertWebhook) -> str:
    """Build a concise <= 15s spoken summary for engineers joining a bridge."""
    clean_summary = re.sub(r"https?://\S+", "", alert.summary).strip().rstrip(".")
    parts = [
        f"{alert.severity.upper()} incident on {alert.service} in {alert.environment}.",
        f"Alert: {alert.alertname}.",
        f"{clean_summary}.",
    ]
    if alert.commander:
        parts.append(f"Incident commander is {alert.commander}.")
    if alert.bridge_channel:
        parts.append(f"Join {alert.bridge_channel}.")
    return " ".join(parts)