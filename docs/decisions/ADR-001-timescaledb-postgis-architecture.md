# ADR-001: Use TimescaleDB HA (PostgreSQL 16 + TimescaleDB + PostGIS)

## Status
Accepted

## Date
2026-12-20

## Context
AirSense stores high-frequency sensor telemetry (`PM2.5`, `PM10`, `NO2`, `O3`, `CO`) alongside geospatial station coordinates, calibration metadata, and alert state.

## Decision
Use `timescale/timescaledb-ha:pg16` as a single PostgreSQL instance providing both TimescaleDB hypertables/continuous aggregates and PostGIS spatial indexing.

## Alternatives Considered
- **InfluxDB + separate PostgreSQL**: Adds cross-database consistency complexity and extra operational overhead.
- **Plain PostgreSQL**: Lacks native automatic time-chunk compression and continuous aggregate refresh policies.

## Consequences
- Single transactional store for stations, calibrations, telemetry, and alerts.
- Standard SQLAlchemy ORM models remain compatible with SQLite in-memory tests while `infra/db/init.sql` configures TimescaleDB hypertables and PostGIS GIST indexes in PostgreSQL.
