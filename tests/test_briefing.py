from app.briefing import format_bridge_briefing
from app.models import AlertWebhook


def test_format_bridge_briefing_with_optional_fields():
    alert = AlertWebhook(
        alertname="HighCheckoutLatency",
        severity="sev1",
        service="payments-api",
        environment="prod",
        summary="Checkout latency exceeded 5 seconds.",
        commander="Alex",
        bridge_channel="#incident-payments",
    )

    assert format_bridge_briefing(alert) == (
        "SEV1 incident on payments-api in prod. "
        "Alert: HighCheckoutLatency. "
        "Checkout latency exceeded 5 seconds. "
        "Incident commander is Alex. "
        "Join #incident-payments."
    )


def test_format_bridge_briefing_removes_url_and_optional_fields():
    alert = AlertWebhook(
        alertname="DiskFull",
        severity="critical",
        service="api",
        summary="Disk usage is high https://status.example.test/disk.",
    )

    result = format_bridge_briefing(alert)

    assert "https://" not in result
    assert "Incident commander" not in result
    assert "Join" not in result
    assert result.startswith("CRITICAL incident on api in prod.")
