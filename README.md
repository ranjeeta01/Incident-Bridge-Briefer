# Incident Bridge Briefer

Incident Bridge Briefer is a FastAPI service that turns an incident webhook
payload into a short spoken briefing and optionally generates an MP3 with
ElevenLabs.

## Project structure

```text
Incident Bridge Briefer/
├── app/
│   ├── briefing.py
│   ├── main.py
│   ├── models.py
│   └── tts.py
├── tests/
│   ├── test_briefer.py
│   ├── test_briefing.py
│   ├── test_main.py
│   └── test_tts.py
├── .github/workflows/ci.yml
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/healthz` | Health check |
| `GET` | `/metrics` | Prometheus metrics |
| `POST` | `/webhook/alert` | Create a briefing and synthesize audio |
| `GET` | `/docs` | Swagger UI |

There is no `GET /` route.

## Local setup

Requires Python 3.12.

```bash
cd '/Users/renz/data/personal project/Incident Bridge Briefer'
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Copy the environment template and set the real key locally:

```bash
cp .env.example .env
```

`.env` is ignored by Git. Start the API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Docker

Start Docker Desktop, then build and run:

```bash
docker build -t incident-briefer .

docker run --rm --name incident-briefer \
  -p 8000:8000 \
  -e ELEVENLABS_API_KEY="$ELEVENLABS_API_KEY" \
  -v "$PWD/artifacts:/app/artifacts" \
  incident-briefer
```

Export the key in the shell before running the container:

```bash
export ELEVENLABS_API_KEY='replace-with-your-local-key'
```

Do not add real keys to the Dockerfile or commit `.env`.

## Test the webhook

```bash
curl -i http://localhost:8000/healthz

curl -i -X POST http://localhost:8000/webhook/alert \
  -H 'Content-Type: application/json' \
  -d '{
    "alertname": "HighCheckoutLatency",
    "severity": "sev1",
    "service": "payments-api",
    "environment": "prod",
    "summary": "Checkout latency exceeded 5 seconds",
    "commander": "Alex",
    "bridge_channel": "#incident-payments"
  }'
```

Successful ElevenLabs synthesis returns an `audio_generated` status and an
`audio_path` such as `artifacts/briefing-f9a644c4.mp3`. Missing keys, TTS
timeouts, and ElevenLabs errors return `fallback_text`.

When using the bind mount, MP3s are written to `./artifacts` on the host. The
response is JSON metadata, not the MP3 binary.

## `/metrics` output

Example (Prometheus text format; values vary):

```text
# HELP tts_briefings_total Briefing outcomes
# TYPE tts_briefings_total counter
tts_briefings_total{outcome="success"} 3.0
tts_briefings_total{outcome="fallback_error"} 1.0
# HELP tts_ttfb_seconds Time to first audio chunk in seconds
# TYPE tts_ttfb_seconds histogram
tts_ttfb_seconds_bucket{le="0.005"} 0.0
tts_ttfb_seconds_bucket{le="0.01"} 0.0
tts_ttfb_seconds_bucket{le="+Inf"} 3.0
tts_ttfb_seconds_count 3.0
tts_ttfb_seconds_sum 4.75
```

Fetch the live output with:

```bash
curl http://localhost:8000/metrics
```

## Tests

Tests mock external TTS behavior and do not require an ElevenLabs key:

```bash
source .venv/bin/activate
python -m pytest -q
```

The GitHub Actions workflow runs the test suite on Python 3.12 and builds the
Docker image.
