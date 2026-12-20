from datetime import datetime
from pydantic import BaseModel, Field


class StationCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40, pattern=r"^[A-Z0-9-]+$")
    name: str = Field(min_length=2, max_length=120)
    zone: str = Field(min_length=2, max_length=80)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    elevation_m: float = Field(default=0.0, ge=-100.0, le=6000.0)
    sensor_model: str = Field(min_length=2, max_length=80)
    is_public: bool = True


class StationOut(BaseModel):
    id: int
    code: str
    name: str
    zone: str
    latitude: float
    longitude: float
    elevation_m: float
    sensor_model: str
    status: str
    is_public: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class CalibrationCreate(BaseModel):
    pollutant: str = Field(pattern=r"^(pm25|pm10|no2|o3|co)$")
    slope: float = Field(gt=0.1, le=5.0)
    intercept: float = Field(ge=-50.0, le=50.0)
    drift_pct: float = Field(ge=0.0, le=100.0)
    expires_days: int = Field(default=90, ge=1, le=730)
    notes: str = Field(default="", max_length=500)


class CalibrationOut(BaseModel):
    id: int
    station_id: int
    pollutant: str
    slope: float
    intercept: float
    drift_pct: float
    calibrated_by: str
    calibrated_at: datetime
    expires_at: datetime
    notes: str

    model_config = {"from_attributes": True}
