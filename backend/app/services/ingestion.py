"""Telemetry ingestion pipeline: calibration, QA checks, AQI, alert rules, metrics."""

import time
from datetime import UTC, datetime, timedelta
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.metrics import (
    ACTIVE_ALERTS,
    INGESTION_ERRORS,
    INGESTION_LATENCY,
    STATION_LATEST_AQI,
    TELEMETRY_INGESTED,
)
from app.models import Alert, AlertRule, SensorCalibration, Station, TelemetryReading
from app.schemas.telemetry import TelemetryIngest
from app.services.aqi import compute_aqi
from app.services.qa_engine import apply_calibration, evaluate_quality_flag
from app.services.streaming import publish_telemetry_event


def _extract_metric(reading: TelemetryReading, metric: str) -> float:
    return float(getattr(reading, metric, 0.0))


async def ingest_reading(
    db: AsyncSession,
    payload: TelemetryIngest,
    commit: bool = True,
) -> tuple[TelemetryReading, int]:
    start = time.perf_counter()
    station = await db.scalar(select(Station).where(Station.code == payload.station_code))
    if station is None:
        INGESTION_ERRORS.labels(reason="unknown_station").inc()
        raise ValueError(f"Unknown station code: {payload.station_code}")

    cals = list(
        (
            await db.scalars(
                select(SensorCalibration).where(SensorCalibration.station_id == station.id)
            )
        ).all()
    )
    prev = await db.scalar(
        select(TelemetryReading)
        .where(TelemetryReading.station_id == station.id)
        .order_by(desc(TelemetryReading.recorded_at))
        .limit(1)
    )
    raw = {
        "pm25": payload.pm25,
        "pm10": payload.pm10,
        "no2": payload.no2,
        "o3": payload.o3,
        "co": payload.co,
    }
    adjusted, _ = apply_calibration(raw, cals)
    ts = payload.recorded_at or datetime.now(UTC)
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=UTC)

    qa_flag = evaluate_quality_flag(
        pm25=adjusted["pm25"],
        pm10=adjusted["pm10"],
        humidity_pct=payload.humidity_pct,
        calibrations=cals,
        previous_pm25=prev.pm25 if prev else None,
        now=ts,
    )
    aqi_res = compute_aqi(
        pm25=adjusted["pm25"],
        pm10=adjusted["pm10"],
        no2=adjusted["no2"],
        o3=adjusted["o3"],
        co=adjusted["co"],
    )

    reading = TelemetryReading(
        station_id=station.id,
        recorded_at=ts,
        pm25=adjusted["pm25"],
        pm10=adjusted["pm10"],
        no2=adjusted["no2"],
        o3=adjusted["o3"],
        co=adjusted["co"],
        temperature_c=payload.temperature_c,
        humidity_pct=payload.humidity_pct,
        aqi=aqi_res.aqi,
        aqi_category=aqi_res.category,
        dominant_pollutant=aqi_res.dominant_pollutant,
        quality_flag=qa_flag,
        source_protocol=payload.source_protocol,
    )
    db.add(reading)
    await db.flush()

    alerts_created = await _evaluate_rules(db, station, reading, ts)
    if commit:
        await db.commit()
        await db.refresh(reading)

    TELEMETRY_INGESTED.labels(
        station_code=station.code,
        protocol=payload.source_protocol,
        quality_flag=qa_flag,
    ).inc()
    STATION_LATEST_AQI.labels(station_code=station.code, zone=station.zone).set(reading.aqi)
    open_cnt = await db.scalar(
        select(func.count(Alert.id)).where(Alert.status.in_(["open", "acknowledged"]))
    )
    ACTIVE_ALERTS.set(open_cnt or 0)
    INGESTION_LATENCY.observe(time.perf_counter() - start)

    await publish_telemetry_event(
        {
            "station_code": station.code,
            "recorded_at": ts.isoformat(),
            "aqi": reading.aqi,
            "pm25": reading.pm25,
            "quality_flag": qa_flag,
        }
    )
    return reading, alerts_created


async def _evaluate_rules(
    db: AsyncSession,
    station: Station,
    reading: TelemetryReading,
    ts: datetime,
) -> int:
    rules = list((await db.scalars(select(AlertRule).where(AlertRule.is_enabled.is_(True)))).all())
    created = 0
    dedup_cutoff = ts - timedelta(minutes=30)

    for rule in rules:
        if rule.zone not in ("*", station.zone):
            continue
        val = _extract_metric(reading, rule.metric)
        if val < rule.threshold_value:
            continue
        existing = await db.scalar(
            select(Alert).where(
                Alert.station_id == station.id,
                Alert.rule_id == rule.id,
                Alert.status == "open",
                Alert.triggered_at >= dedup_cutoff,
            )
        )
        if existing is not None:
            continue
        db.add(
            Alert(
                station_id=station.id,
                rule_id=rule.id,
                metric=rule.metric,
                measured_value=round(val, 2),
                threshold_value=rule.threshold_value,
                severity=rule.severity,
                status="open",
                message=(
                    f"{station.code} ({station.zone}) {rule.metric.upper()}={val:.1f} "
                    f"exceeded threshold {rule.threshold_value:.1f}"
                ),
                triggered_at=ts,
            )
        )
        created += 1
    return created
