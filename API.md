# AirSense — API Reference

Base prefix: `/api/v1` (except `/metrics` at root).

## Authentication
- `POST /auth/login`: Authenticate with email/password; returns JWT Bearer token.
- `POST /auth/register`: Register a new `analyst` account.
- `GET /auth/me`: Return authenticated user profile.

## Stations & Calibration
- `GET /stations`: List stations; optional `zone`, `near_lat`, `near_lon`, `radius_km`.
- `POST /stations`: Create monitoring station (requires `analyst` or `admin`).
- `GET /stations/{code}/calibrations`: List calibration history.
- `POST /stations/{code}/calibrations`: Record new calibration metadata (requires `analyst` or `admin`).

## Telemetry & Alerts
- `POST /telemetry`: Ingest single reading (`analyst`/`admin`).
- `POST /telemetry/batch`: Ingest up to 500 readings transactionally (`analyst`/`admin`).
- `GET /telemetry`: Query recent readings (`station_code`, `quality_flag`, `limit`).
- `GET /alerts`: List threshold alerts (`status_filter`).
- `POST /alerts/{id}/acknowledge`: Mark alert `acknowledged` (`analyst`/`admin`).
- `POST /alerts/{id}/resolve`: Mark alert `resolved` (`analyst`/`admin`).
- `GET /alerts/rules` / `POST /alerts/rules`: List or create alert rules (`POST` requires `admin`).

## Public & Analytics
- `GET /health`: Readiness probe (`{"status": "ok"}`).
- `GET /public/overview`: Public-only stations, AQI summary, and hotspot clusters.
- `GET /analytics/overview`: Full network overview including private stations and QA flag counts.
- `GET /analytics/trends`: Hourly AQI & PM2.5 trend buckets (`station_code`, `hours`).
- `GET /analytics/hotspots`: Spatial hotspot clusters.
- `GET /metrics`: Prometheus exposition format.

## Error Convention
Standard FastAPI HTTP errors with JSON `{"detail": "<reason>"}` (`401`, `403`, `404`, `409`, `422`).
