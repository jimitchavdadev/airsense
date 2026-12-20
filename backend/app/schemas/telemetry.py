from datetime import datetime
from pydantic import BaseModel, Field


class TelemetryIngest(BaseModel):
    station_code: str = Field(min_length=2, max_length=40)
    recorded_at: datetime | None = None
    pm25: float = Field(ge=0.0, le=1500.0)
    pm10: float = Field(ge=0.0, le=2000.0)
    no2: float = Field(ge=0.0, le=1000.0)
    o3: float = Field(ge=0.0, le=800.0)
    co: float = Field(ge=0.0, le=100.0)
    temperature_c: float = Field(ge=-50.0, le=65.0)
    humidity_pct: float = Field(ge=0.0, le=100.0)
    source_protocol: str = Field(default="http", pattern=r"^(http|mqtt|kafka)$")


class TelemetryOut(BaseModel):
    id: int
    station_id: int
    recorded_at: datetime
    pm25: float
    pm10: float
    no2: float
    o3: float
    co: float
    temperature_c: float
    humidity_pct: float
    aqi: int
    aqi_category: str
    dominant_pollutant: str
    quality_flag: str
    source_protocol: str

    model_config = {"from_attributes": True}


class BatchIngestRequest(BaseModel):
    readings: list[TelemetryIngest] = Field(min_length=1, max_length=500)


class BatchIngestResponse(BaseModel):
    ingested_count: int
    alerts_triggered: int
    flagged_count: int
