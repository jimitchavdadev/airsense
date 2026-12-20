from datetime import datetime
from pydantic import BaseModel, Field


class AlertRuleCreate(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    metric: str = Field(pattern=r"^(aqi|pm25|pm10|no2|o3|co)$")
    threshold_value: float = Field(gt=0.0, le=2000.0)
    severity: str = Field(default="high", pattern=r"^(low|medium|high|critical)$")
    zone: str = Field(default="*", min_length=1, max_length=80)


class AlertRuleOut(BaseModel):
    id: int
    name: str
    metric: str
    threshold_value: float
    severity: str
    zone: str
    is_enabled: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertOut(BaseModel):
    id: int
    station_id: int
    station_code: str | None = None
    station_name: str | None = None
    rule_id: int | None
    metric: str
    measured_value: float
    threshold_value: float
    severity: str
    status: str
    message: str
    triggered_at: datetime
    acknowledged_by: str | None
    acknowledged_at: datetime | None
    resolved_at: datetime | None

    model_config = {"from_attributes": True}
