# AirSense — System Design

## Architecture Overview

1. **Ingestion Layer**: Accepts JSON payloads via `POST /api/v1/telemetry` (single) or `POST /api/v1/telemetry/batch`, plus asynchronous MQTT messages on `airsense/stations/+/telemetry`.
2. **Calibration & QA Pipeline** (`app/services/qa_engine.py`, `app/services/ingestion.py`):
   - Fetches latest per-pollutant `SensorCalibration` for the target station and applies `adjusted = max(0, raw * slope + intercept)`.
   - Evaluates physical and operational constraints (`SENSOR_FAULT`, `HUMIDITY_INTERFERENCE`, `OUTLIER_SPIKE`, `CALIBRATION_DRIFT`, or `VALID`).
3. **EPA AQI Engine** (`app/services/aqi.py`): Computes sub-indices across `pm25`, `pm10`, `no2`, `o3`, and `co` using US EPA breakpoints, deriving overall AQI, category, and dominant pollutant.
4. **Alerting Engine**: Evaluates enabled `AlertRule` records (global `*` or station `zone`), deduplicating open alerts within a 30-minute window.
5. **Spatial Hotspot Clustering** (`app/services/hotspot.py`): Clusters elevated-AQI stations (`AQI >= 101`) within an 8 km Haversine radius to compute cluster centroid, radius, and severity.
6. **Event Streaming & Metrics**: Publishes ingested telemetry summaries to Kafka (`airsense.telemetry.raw`) when enabled and exports Prometheus counters, gauges, and histograms at `/metrics`.
7. **Presentation Layer**: React SPA supporting operator diagnostics (alerts, calibration, QA flags, ingestion) and a filtered public portal (`/api/v1/public/overview`).
