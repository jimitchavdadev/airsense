from datetime import datetime
from pydantic import BaseModel


class StationSnapshot(BaseModel):
    station_id: int
    code: str
    name: str
    zone: str
    latitude: float
    longitude: float
    status: str
    latest_aqi: int | None
    aqi_category: str | None
    dominant_pollutant: str | None
    pm25: float | None
    pm10: float | None
    no2: float | None
    quality_flag: str | None
    last_recorded_at: datetime | None


class HotspotCluster(BaseModel):
    cluster_id: str
    zone: str
    center_lat: float
    center_lon: float
    radius_km: float
    station_count: int
    station_codes: list[str]
    max_aqi: int
    avg_aqi: float
    severity: str


class TrendPoint(BaseModel):
    bucket: datetime
    avg_aqi: float
    max_aqi: int
    avg_pm25: float
    sample_count: int


class NetworkOverview(BaseModel):
    total_stations: int
    active_stations: int
    flagged_readings_24h: int
    open_alerts: int
    network_avg_aqi: float
    max_aqi: int
    worst_zone: str | None
    stations: list[StationSnapshot]
    hotspots: list[HotspotCluster]
