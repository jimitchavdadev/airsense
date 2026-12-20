"""Network overview, station snapshots, and hourly trend aggregation."""

from datetime import UTC, datetime, timedelta
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Alert, Station, TelemetryReading
from app.schemas.analytics import NetworkOverview, StationSnapshot, TrendPoint
from app.services.hotspot import detect_hotspots


async def build_station_snapshots(
    db: AsyncSession,
    public_only: bool = False,
) -> list[StationSnapshot]:
    stmt = select(Station).order_by(Station.code)
    if public_only:
        stmt = stmt.where(Station.is_public.is_(True))
    stations = list((await db.scalars(stmt)).all())
    snapshots: list[StationSnapshot] = []

    for st in stations:
        latest = await db.scalar(
            select(TelemetryReading)
            .where(TelemetryReading.station_id == st.id)
            .order_by(desc(TelemetryReading.recorded_at))
            .limit(1)
        )
        snapshots.append(
            StationSnapshot(
                station_id=st.id,
                code=st.code,
                name=st.name,
                zone=st.zone,
                latitude=st.latitude,
                longitude=st.longitude,
                status=st.status,
                latest_aqi=latest.aqi if latest else None,
                aqi_category=latest.aqi_category if latest else None,
                dominant_pollutant=latest.dominant_pollutant if latest else None,
                pm25=latest.pm25 if latest else None,
                pm10=latest.pm10 if latest else None,
                no2=latest.no2 if latest else None,
                quality_flag=latest.quality_flag if latest else None,
                last_recorded_at=latest.recorded_at if latest else None,
            )
        )
    return snapshots


async def get_network_overview(
    db: AsyncSession,
    public_only: bool = False,
) -> NetworkOverview:
    snapshots = await build_station_snapshots(db, public_only=public_only)
    hotspots = detect_hotspots(snapshots)

    cutoff = datetime.now(UTC) - timedelta(hours=24)
    flagged_24h = await db.scalar(
        select(func.count(TelemetryReading.id)).where(
            TelemetryReading.recorded_at >= cutoff,
            TelemetryReading.quality_flag != "VALID",
        )
    )
    open_alerts = await db.scalar(
        select(func.count(Alert.id)).where(Alert.status.in_(["open", "acknowledged"]))
    )

    aqi_values = [s.latest_aqi for s in snapshots if s.latest_aqi is not None]
    avg_aqi = round(sum(aqi_values) / len(aqi_values), 1) if aqi_values else 0.0
    max_aqi = max(aqi_values) if aqi_values else 0
    worst = max(
        (s for s in snapshots if s.latest_aqi is not None),
        key=lambda s: s.latest_aqi or 0,
        default=None,
    )

    return NetworkOverview(
        total_stations=len(snapshots),
        active_stations=sum(1 for s in snapshots if s.status == "active"),
        flagged_readings_24h=int(flagged_24h or 0),
        open_alerts=int(open_alerts or 0),
        network_avg_aqi=avg_aqi,
        max_aqi=max_aqi,
        worst_zone=worst.zone if worst else None,
        stations=snapshots,
        hotspots=hotspots,
    )


async def get_aqi_trends(
    db: AsyncSession,
    station_code: str | None = None,
    hours: int = 24,
) -> list[TrendPoint]:
    cutoff = datetime.now(UTC) - timedelta(hours=hours)
    stmt = select(TelemetryReading).where(TelemetryReading.recorded_at >= cutoff)
    if station_code:
        station = await db.scalar(select(Station).where(Station.code == station_code))
        if station is None:
            return []
        stmt = stmt.where(TelemetryReading.station_id == station.id)
    stmt = stmt.order_by(TelemetryReading.recorded_at.asc())
    rows = list((await db.scalars(stmt)).all())

    buckets: dict[datetime, list[TelemetryReading]] = {}
    for row in rows:
        ts = row.recorded_at
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=UTC)
        bucket = ts.replace(minute=0, second=0, microsecond=0)
        buckets.setdefault(bucket, []).append(row)

    points = [
        TrendPoint(
            bucket=b,
            avg_aqi=round(sum(r.aqi for r in grp) / len(grp), 1),
            max_aqi=max(r.aqi for r in grp),
            avg_pm25=round(sum(r.pm25 for r in grp) / len(grp), 2),
            sample_count=len(grp),
        )
        for b, grp in sorted(buckets.items())
    ]
    return points
