from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import require_roles
from app.core.database import get_db
from app.models import Station, TelemetryReading, User
from app.schemas.telemetry import (
    BatchIngestRequest,
    BatchIngestResponse,
    TelemetryIngest,
    TelemetryOut,
)
from app.services.ingestion import ingest_reading

router = APIRouter(prefix="/telemetry", tags=["telemetry"])


@router.post("", response_model=TelemetryOut, status_code=status.HTTP_201_CREATED)
async def ingest_single(
    payload: TelemetryIngest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("admin", "analyst")),
) -> TelemetryReading:
    try:
        reading, _ = await ingest_reading(db, payload)
        return reading
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/batch", response_model=BatchIngestResponse, status_code=status.HTTP_201_CREATED)
async def ingest_batch(
    payload: BatchIngestRequest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("admin", "analyst")),
) -> BatchIngestResponse:
    alerts_total = 0
    flagged = 0
    for item in payload.readings:
        try:
            reading, alerts = await ingest_reading(db, item, commit=False)
        except ValueError as exc:
            await db.rollback()
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
        alerts_total += alerts
        if reading.quality_flag != "VALID":
            flagged += 1
    await db.commit()
    return BatchIngestResponse(
        ingested_count=len(payload.readings),
        alerts_triggered=alerts_total,
        flagged_count=flagged,
    )


@router.get("", response_model=list[TelemetryOut])
async def list_readings(
    station_code: str | None = None,
    quality_flag: str | None = None,
    limit: int = Query(default=50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
) -> list[TelemetryReading]:
    stmt = select(TelemetryReading).order_by(desc(TelemetryReading.recorded_at)).limit(limit)
    if station_code:
        station = await db.scalar(select(Station).where(Station.code == station_code))
        if station is None:
            return []
        stmt = stmt.where(TelemetryReading.station_id == station.id)
    if quality_flag:
        stmt = stmt.where(TelemetryReading.quality_flag == quality_flag)
    return list((await db.scalars(stmt)).all())
