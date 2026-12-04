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

## Requirements
Docker Desktop + Docker Compose, or Python 3.11+.

## Runbook A: Docker
```bash
docker compose up --build
