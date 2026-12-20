# AirSense — Pollution Intelligence Network

AirSense is a production-grade environmental telemetry and air-quality intelligence platform that ingests multi-pollutant sensor readings (`PM2.5`, `PM10`, `NO2`, `O3`, `CO`, temperature, humidity), applies sensor calibration metadata, runs deterministic data-quality validation, computes US EPA AQI, detects spatial pollution hotspots, triggers threshold alerts, and exposes both an operator command center and a public air-quality portal.

## Problem & Solution

Urban air-quality networks struggle with uncalibrated low-cost sensors, noisy spikes under high humidity, delayed hotspot detection, and fragmented alerting. AirSense unifies:
- **Multi-protocol ingestion**: REST batch/single endpoints, Mosquitto MQTT subscriber bridge, and Redpanda/Kafka event publishing.
- **Calibration & QA Engine**: Per-pollutant linear calibration (`slope`, `intercept`, `drift_pct`, expiry tracking) and automatic QA flags (`VALID`, `CALIBRATION_DRIFT`, `OUTLIER_SPIKE`, `SENSOR_FAULT`, `HUMIDITY_INTERFERENCE`).
- **Spatial & Time-Series Storage**: TimescaleDB hypertables + continuous hourly rollups + PostGIS spatial indexing.
- **Observability**: Prometheus metrics (`/metrics`) + alert rules + Grafana provisioning.

## Technology Stack

- **Frontend**: React 19, TypeScript, Vite, Lucide icons, Vitest, Playwright
- **Backend**: Python, FastAPI, SQLAlchemy 2.0 (async), PyJWT, pwdlib (Argon2), Prometheus client
- **Database**: TimescaleDB HA (PostgreSQL 16 + TimescaleDB + PostGIS)
- **Streaming & Monitoring**: Eclipse Mosquitto (MQTT), Redpanda (Kafka API), Prometheus, Grafana

## Quick Start

### Option 1: Full Docker Compose Stack
```bash
cp .env.example .env
docker compose up --build -d
```
- Web UI: http://localhost:3101
- API Docs: http://localhost:8101/docs
- Prometheus: http://localhost:9091
- Grafana: http://localhost:3201

### Option 2: Local Backend + Frontend
```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8101
```
```bash
cd frontend
npm install && npm run dev
```

Demo operator credentials (seeded automatically when `AUTO_SEED_DEMO=true`):
- Analyst: `analyst@airsense.io` / `AnalystPass123!`
- Admin: `admin@airsense.io` / `AdminPass123!`
