from datetime import UTC, datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import require_roles
from app.core.database import get_db
from app.models import Alert, AlertRule, Station, User
from app.schemas.alert import AlertOut, AlertRuleCreate, AlertRuleOut

router = APIRouter(prefix="/alerts", tags=["alerts"])


def _to_alert_out(alert: Alert, station_map: dict[int, Station]) -> AlertOut:
    st = station_map.get(alert.station_id)
    return AlertOut(
        id=alert.id,
        station_id=alert.station_id,
        station_code=st.code if st else None,
        station_name=st.name if st else None,
        rule_id=alert.rule_id,
        metric=alert.metric,
        measured_value=alert.measured_value,
        threshold_value=alert.threshold_value,
        severity=alert.severity,
        status=alert.status,
        message=alert.message,
        triggered_at=alert.triggered_at,
        acknowledged_by=alert.acknowledged_by,
        acknowledged_at=alert.acknowledged_at,
        resolved_at=alert.resolved_at,
    )


@router.get("", response_model=list[AlertOut])
async def list_alerts(
    status_filter: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[AlertOut]:
    stmt = select(Alert).order_by(desc(Alert.triggered_at)).limit(100)
    if status_filter:
        stmt = stmt.where(Alert.status == status_filter)
    alerts = list((await db.scalars(stmt)).all())
    stations = list((await db.scalars(select(Station))).all())
    station_map = {s.id: s for s in stations}
    return [_to_alert_out(a, station_map) for a in alerts]


@router.post("/{alert_id}/acknowledge", response_model=AlertOut)
async def acknowledge_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles("admin", "analyst")),
) -> AlertOut:
    alert = await db.get(Alert, alert_id)
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    if alert.status == "resolved":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Alert already resolved")
    alert.status = "acknowledged"
    alert.acknowledged_by = user.full_name
    alert.acknowledged_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(alert)
    st = await db.get(Station, alert.station_id)
    return _to_alert_out(alert, {st.id: st} if st else {})


@router.post("/{alert_id}/resolve", response_model=AlertOut)
async def resolve_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles("admin", "analyst")),
) -> AlertOut:
    alert = await db.get(Alert, alert_id)
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    alert.status = "resolved"
    if not alert.acknowledged_by:
        alert.acknowledged_by = user.full_name
        alert.acknowledged_at = datetime.now(UTC)
    alert.resolved_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(alert)
    st = await db.get(Station, alert.station_id)
    return _to_alert_out(alert, {st.id: st} if st else {})


@router.get("/rules", response_model=list[AlertRuleOut])
async def list_rules(db: AsyncSession = Depends(get_db)) -> list[AlertRule]:
    return list((await db.scalars(select(AlertRule).order_by(AlertRule.id))).all())


@router.post("/rules", response_model=AlertRuleOut, status_code=status.HTTP_201_CREATED)
async def create_rule(
    payload: AlertRuleCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("admin")),
) -> AlertRule:
    existing = await db.scalar(select(AlertRule).where(AlertRule.name == payload.name))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Rule name exists")
    rule = AlertRule(**payload.model_dump())
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule
