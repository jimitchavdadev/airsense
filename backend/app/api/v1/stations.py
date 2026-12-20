from datetime import UTC, datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import require_roles
from app.core.database import get_db
from app.models import SensorCalibration, Station, User
from app.schemas.station import (
    CalibrationCreate,
    CalibrationOut,
    StationCreate,
    StationOut,
)
from app.services.hotspot import haversine_km

router = APIRouter(prefix="/stations", tags=["stations"])


@router.get("", response_model=list[StationOut])
async def list_stations(
    zone: str | None = None,
    near_lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    near_lon: float | None = Query(default=None, ge=-180.0, le=180.0),
    radius_km: float = Query(default=10.0, gt=0.1, le=500.0),
    db: AsyncSession = Depends(get_db),
) -> list[Station]:
    stmt = select(Station).order_by(Station.code)
    if zone:
        stmt = stmt.where(Station.zone == zone)
    rows = list((await db.scalars(stmt)).all())
    if near_lat is not None and near_lon is not None:
        rows = [
            s for s in rows if haversine_km(near_lat, near_lon, s.latitude, s.longitude) <= radius_km
        ]
    return rows


@router.post("", response_model=StationOut, status_code=status.HTTP_201_CREATED)
async def create_station(
    payload: StationCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("admin", "analyst")),
) -> Station:
    existing = await db.scalar(select(Station).where(Station.code == payload.code))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Station code exists")
    station = Station(**payload.model_dump())
    db.add(station)
    await db.commit()
    await db.refresh(station)
    return station


@router.get("/{station_code}/calibrations", response_model=list[CalibrationOut])
async def list_calibrations(
    station_code: str,
    db: AsyncSession = Depends(get_db),
) -> list[SensorCalibration]:
    station = await db.scalar(select(Station).where(Station.code == station_code))
    if station is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Station not found")
    stmt = (
        select(SensorCalibration)
        .where(SensorCalibration.station_id == station.id)
        .order_by(desc(SensorCalibration.calibrated_at))
    )
    return list((await db.scalars(stmt)).all())


@router.post(
    "/{station_code}/calibrations",
    response_model=CalibrationOut,
    status_code=status.HTTP_201_CREATED,
)
async def record_calibration(
    station_code: str,
    payload: CalibrationCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles("admin", "analyst")),
) -> SensorCalibration:
    station = await db.scalar(select(Station).where(Station.code == station_code))
    if station is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Station not found")
    now = datetime.now(UTC)
    cal = SensorCalibration(
        station_id=station.id,
        pollutant=payload.pollutant,
        slope=payload.slope,
        intercept=payload.intercept,
        drift_pct=payload.drift_pct,
        calibrated_by=user.full_name,
        calibrated_at=now,
        expires_at=now + timedelta(days=payload.expires_days),
        notes=payload.notes,
    )
    db.add(cal)
    await db.commit()
    await db.refresh(cal)
    return cal
