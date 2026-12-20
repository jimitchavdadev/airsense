# AirSense — Development Guide

## Prerequisites
- Python 3.12+
- Node.js 20+ & npm
- Docker & Docker Compose (for TimescaleDB/PostGIS, Mosquitto, Redpanda, Prometheus, Grafana)

## Backend Setup
```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/uvicorn app.main:app --reload --port 8101
```

## Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## Environment Variables
Copy `.env.example` to `.env` and adjust:
- `DATABASE_URL`: PostgreSQL/TimescaleDB async connection string.
- `MQTT_ENABLED` / `KAFKA_ENABLED`: Enable live broker bridges when Docker services are running.
- `AUTO_SEED_DEMO`: Seeds 6 realistic Bay Area monitoring stations, 24h telemetry, calibrations, alert rules, and demo accounts on empty startup.

## Line-Limit Compliance
Run `make lint-lines` from the repository root to verify every source, test, and configuration file is <= 200 lines.
