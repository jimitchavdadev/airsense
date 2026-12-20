# AirSense — Database Design

## Engine & Extensions
- PostgreSQL 16 with **TimescaleDB** (`timescaledb`) and **PostGIS** (`postgis`) via `timescale/timescaledb-ha:pg16`.
- Local isolated unit tests use SQLite (`sqlite+aiosqlite:///:memory:`), while production/integration runs execute against TimescaleDB + PostGIS.

## Core Entities

1. `users`: Operator accounts (`id`, `email`, `full_name`, `hashed_password`, `role` in `admin|analyst`, `is_active`, `created_at`).
2. `stations`: Monitoring nodes (`id`, `code`, `name`, `zone`, `latitude`, `longitude`, `elevation_m`, `sensor_model`, `status`, `is_public`, `created_at`).
   - PostGIS functional GIST index `idx_stations_geog` on `ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)::geography`.
3. `sensor_calibrations`: Span/zero calibration records (`station_id`, `pollutant`, `slope`, `intercept`, `drift_pct`, `calibrated_by`, `calibrated_at`, `expires_at`, `notes`).
4. `telemetry_readings` (TimescaleDB Hypertable):
   - Partition column: `recorded_at` (`1 day` chunk interval).
   - Columnstore compression enabled (`segmentby = 'station_id'`, `orderby = 'recorded_at DESC'`, policy after `7 days`).
   - Composite index `(station_id, recorded_at DESC)`.
5. `telemetry_hourly` (Continuous Aggregate): Hourly `time_bucket` rollups for `avg_pm25`, `max_pm25`, `avg_aqi`, `max_aqi`, refreshed every 15 minutes.
6. `alert_rules` & `alerts`: Threshold rule definitions and alert lifecycle records (`open`, `acknowledged`, `resolved`).
