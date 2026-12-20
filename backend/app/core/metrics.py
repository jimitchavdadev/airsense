from prometheus_client import Counter, Gauge, Histogram

TELEMETRY_INGESTED = Counter(
    "airsense_telemetry_ingested_total",
    "Total telemetry readings ingested",
    ["station_code", "protocol", "quality_flag"],
)

INGESTION_ERRORS = Counter(
    "airsense_ingestion_errors_total",
    "Total telemetry ingestion errors",
    ["reason"],
)

STATION_LATEST_AQI = Gauge(
    "airsense_station_latest_aqi",
    "Latest calculated EPA AQI per monitoring station",
    ["station_code", "zone"],
)

ACTIVE_ALERTS = Gauge(
    "airsense_active_alerts",
    "Number of currently open or acknowledged threshold alerts",
)

INGESTION_LATENCY = Histogram(
    "airsense_ingestion_latency_seconds",
    "Latency of telemetry ingestion pipeline",
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0),
)
