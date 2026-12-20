# Architectural Decisions

- **ADR-001**: [TimescaleDB + PostGIS Unified Storage](docs/decisions/ADR-001-timescaledb-postgis-architecture.md) — selected `timescale/timescaledb-ha:pg16` instead of separate InfluxDB + PostgreSQL instances to keep transactional station/calibration metadata, spatial queries, and time-series hypertables in one ACID engine.
- **ADR-002**: Dual-mode broker integration — MQTT (`aiomqtt`) and Kafka (`aiokafka`) are decoupled behind configuration flags (`MQTT_ENABLED`, `KAFKA_ENABLED`) with graceful reconnect/fallback so local development and CI remain deterministic without external broker failures crashing ingestion.
- **ADR-003**: Deterministic SVG spatial map — rendered station coordinates and hotspot clusters directly via responsive SVG rather than external tile servers so the UI works reliably offline/air-gapped with zero third-party API key requirements and full keyboard accessibility.
