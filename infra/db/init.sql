CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS stations (
    id BIGSERIAL PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    zone TEXT NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    elevation_m DOUBLE PRECISION NOT NULL DEFAULT 0,
    sensor_model TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    is_public BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_stations_geog
    ON stations USING GIST ((ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)::geography));

CREATE TABLE IF NOT EXISTS sensor_calibrations (
    id BIGSERIAL PRIMARY KEY,
    station_id BIGINT NOT NULL REFERENCES stations(id) ON DELETE CASCADE,
    pollutant TEXT NOT NULL,
    slope DOUBLE PRECISION NOT NULL DEFAULT 1.0,
    intercept DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    drift_pct DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    calibrated_by TEXT NOT NULL,
    calibrated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL,
    notes TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS telemetry_readings (
    id BIGSERIAL,
    station_id BIGINT NOT NULL REFERENCES stations(id) ON DELETE CASCADE,
    recorded_at TIMESTAMPTZ NOT NULL,
    pm25 DOUBLE PRECISION NOT NULL,
    pm10 DOUBLE PRECISION NOT NULL,
    no2 DOUBLE PRECISION NOT NULL,
    o3 DOUBLE PRECISION NOT NULL,
    co DOUBLE PRECISION NOT NULL,
    temperature_c DOUBLE PRECISION NOT NULL,
    humidity_pct DOUBLE PRECISION NOT NULL,
    aqi INTEGER NOT NULL,
    aqi_category TEXT NOT NULL,
    dominant_pollutant TEXT NOT NULL,
    quality_flag TEXT NOT NULL DEFAULT 'VALID',
    source_protocol TEXT NOT NULL DEFAULT 'http',
    PRIMARY KEY (id, recorded_at)
);

SELECT create_hypertable('telemetry_readings', 'recorded_at', if_not_exists => TRUE);
SELECT set_chunk_time_interval('telemetry_readings', INTERVAL '1 day');

ALTER TABLE telemetry_readings SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'station_id',
    timescaledb.compress_orderby = 'recorded_at DESC'
);
SELECT add_compression_policy('telemetry_readings', INTERVAL '7 days', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_telemetry_station_time
    ON telemetry_readings (station_id, recorded_at DESC);

CREATE MATERIALIZED VIEW IF NOT EXISTS telemetry_hourly
WITH (timescaledb.continuous) AS
SELECT
    time_bucket(INTERVAL '1 hour', recorded_at) AS bucket,
    station_id,
    COUNT(*) AS sample_count,
    AVG(pm25) AS avg_pm25,
    MAX(pm25) AS max_pm25,
    AVG(aqi) AS avg_aqi,
    MAX(aqi) AS max_aqi
FROM telemetry_readings
GROUP BY bucket, station_id
WITH NO DATA;

SELECT add_continuous_aggregate_policy(
    'telemetry_hourly',
    start_offset => INTERVAL '30 days',
    end_offset => INTERVAL '5 minutes',
    schedule_interval => INTERVAL '15 minutes',
    if_not_exists => TRUE
);
