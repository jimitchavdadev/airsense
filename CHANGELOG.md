# Changelog

## [1.0.0] - 2026-12-20
### Added
- Initial production release of AirSense Pollution Intelligence Network.
- FastAPI backend with JWT/Argon2 auth, station & calibration management, EPA AQI engine, QA flag evaluation, spatial hotspot clustering, alert rules/lifecycle, MQTT & Kafka streaming bridges, and Prometheus metrics.
- TimescaleDB + PostGIS schema with hypertable partitioning, compression policy, and hourly continuous aggregate.
- React 19 + TypeScript dashboard with operator/public views, spatial hotspot map, trend visualization, calibration modal, and telemetry ingest drawer.
- Full test suite (Pytest, Vitest, Playwright) and 11-document engineering documentation set.
