# Predictive Maintenance Dashboard with Real-Time Alerts

## Summary
This project simulates industrial equipment telemetry, trains a Random Forest binary classifier to predict failure within the next 24 hours, serves predictions through FastAPI, and displays live sensor values, failure probability, trends and alerts in Streamlit.

Five metrics: temperature (°C), vibration (mm/s), pressure (bar), current (A), motor speed (RPM). Alert threshold defaults to 0.70. Alerts can use HTTP webhook or SMTP email. Without credentials, alerts are recorded in the dashboard.

**Educational prototype:** historical labels and live readings are synthetic. Validate using real labeled plant data before operational use.

## Architecture and requirement mapping
1. `scripts/generate_historical.py` creates historical labeled data with five sensor metrics.
2. `scripts/train_model.py` trains a preprocessing + RandomForest pipeline; target is `failure_within_24h`.
3. `app/model_service.py` serves `/health` and `/predict` endpoints using FastAPI.
4. `app/dashboard.py` simulates a new sensor event every few seconds and displays five values, predicted risk, charts, drift status and alert history.
5. `app/alerts.py` sends a webhook or SMTP email when probability is at least 0.70 (five-minute cooldown).
6. Dockerfiles and `docker-compose.yml` containerize the model API and dashboard.

| Assignment requirement | Project implementation |
|---|---|
| Streaming sensor data or simulated generator; 5 metrics | Dashboard simulator + `scripts/simulate_stream.py`; five metrics |
| Binary classifier for failure in 24 hours | Random Forest in `scripts/train_model.py`; labeled target |
| Real-time dashboard | Streamlit dashboard with live readings, probability, trends and alerts |
| Email/SMS/webhook alert over threshold | SMTP or webhook adapter in `app/alerts.py` |
| Docker containers and deployment runbook | `Dockerfile.api`, `Dockerfile.dashboard`, `docker-compose.yml`, this README |

## Requirements
Docker Desktop + Docker Compose, or Python 3.11+.

## Runbook A: Docker (recommended)
From the project directory:
```bash
docker compose up --build
