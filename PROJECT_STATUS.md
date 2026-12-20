# AirSense — Project Status

## Current Phase
Phase 9–10: Documentation, Verification, and Git Delivery

## Completed Functionality
- FastAPI async backend (`backend/app/`) with JWT + Argon2 auth, RBAC (`admin`, `analyst`), stations, calibration metadata, single/batch telemetry ingestion, EPA AQI calculation, QA flag engine, spatial hotspot clustering, threshold alert lifecycle (`open` -> `acknowledged` -> `resolved`), and Prometheus `/metrics`.
- TimescaleDB + PostGIS schema (`infra/db/init.sql`) with `telemetry_readings` hypertable, columnstore compression, `telemetry_hourly` continuous aggregate, and PostGIS geography index on `stations`.
- Mosquitto MQTT consumer and Redpanda/Kafka producer bridge (`app/services/streaming.py`).
- React + TypeScript dashboard (`frontend/src/`) with operator vs public portal toggle, interactive spatial hotspot SVG map, 24h AQI trend chart, threshold alert workflow, calibration modal, and telemetry ingest drawer.
- Prometheus + Grafana provisioning (`infra/prometheus/`, `infra/grafana/`).

## Next Actions
1. Complete full verification (Pytest, Vitest, TimescaleDB live API check, Playwright E2E, line-limit & folder-size check).
2. Merge `feat/airsense-platform` into `main` and push to GitHub.
