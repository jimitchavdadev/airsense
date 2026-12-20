from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.analytics import HotspotCluster, NetworkOverview, TrendPoint
from app.services.analytics import get_aqi_trends, get_network_overview

router = APIRouter(tags=["public"])


@router.get("/health")
async def health(db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "service": "airsense-api"}


@router.get("/public/overview", response_model=NetworkOverview)
async def public_overview(db: AsyncSession = Depends(get_db)) -> NetworkOverview:
    return await get_network_overview(db, public_only=True)


@router.get("/analytics/overview", response_model=NetworkOverview)
async def network_overview(db: AsyncSession = Depends(get_db)) -> NetworkOverview:
    return await get_network_overview(db, public_only=False)


@router.get("/analytics/trends", response_model=list[TrendPoint])
async def aqi_trends(
    station_code: str | None = None,
    hours: int = Query(default=24, ge=1, le=168),
    db: AsyncSession = Depends(get_db),
) -> list[TrendPoint]:
    return await get_aqi_trends(db, station_code=station_code, hours=hours)


@router.get("/analytics/hotspots", response_model=list[HotspotCluster])
async def hotspots(db: AsyncSession = Depends(get_db)) -> list[HotspotCluster]:
    overview = await get_network_overview(db, public_only=False)
    return overview.hotspots
