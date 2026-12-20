"""Realistic environmental seed generator for local demonstration."""

from datetime import UTC, datetime, timedelta
from math import sin
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import hash_password
from app.models import AlertRule, SensorCalibration, Station, User
from app.schemas.telemetry import TelemetryIngest
from app.services.ingestion import ingest_reading

DEMO_STATIONS = [
    ("AS-IND-01", "Harbor Industrial Gate", "Industrial East", 37.7685, -122.3885, 12.0, "AeroNode-Pro-PM2"),
    ("AS-IND-02", "Refinery Corridor North", "Industrial East", 37.7812, -122.3991, 18.0, "AeroNode-Pro-PM2"),
    ("AS-URB-01", "Civic Transit Hub", "Downtown Core", 37.7793, -122.4193, 24.0, "MetroAir-X4"),
    ("AS-URB-02", "Market Boulevard East", "Downtown Core", 37.7865, -122.4045, 15.0, "MetroAir-X4"),
    ("AS-RES-01", "Sunset Coastal Park", "Coastal West", 37.7598, -122.4951, 32.0, "EcoSense-Lite"),
    ("AS-RES-02", "Presidio Canopy", "Coastal West", 37.7989, -122.4662, 56.0, "EcoSense-Lite"),
]


async def seed_demo_data(db: AsyncSession) -> None:
    user_count = await db.scalar(select(func.count(User.id)))
    if (user_count or 0) == 0:
        db.add_all(
            [
                User(
                    email="admin@airsense.io",
                    full_name="AirSense Lead Architect",
                    hashed_password=hash_password("AdminPass123!"),
                    role="admin",
                ),
                User(
                    email="analyst@airsense.io",
                    full_name="Environmental Analyst",
                    hashed_password=hash_password("AnalystPass123!"),
                    role="analyst",
                ),
            ]
        )
        await db.flush()

    rule_count = await db.scalar(select(func.count(AlertRule.id)))
    if (rule_count or 0) == 0:
        db.add_all(
            [
                AlertRule(
                    name="Unhealthy AQI Threshold",
                    metric="aqi",
                    threshold_value=151.0,
                    severity="high",
                    zone="*",
                ),
                AlertRule(
                    name="Industrial PM2.5 Spike",
                    metric="pm25",
                    threshold_value=55.5,
                    severity="critical",
                    zone="Industrial East",
                ),
            ]
        )
        await db.flush()

    station_count = await db.scalar(select(func.count(Station.id)))
    if (station_count or 0) > 0:
        await db.commit()
        return

    now = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    stations: list[Station] = []
    for code, name, zone, lat, lon, elev, model in DEMO_STATIONS:
        st = Station(
            code=code,
            name=name,
            zone=zone,
            latitude=lat,
            longitude=lon,
            elevation_m=elev,
            sensor_model=model,
        )
        db.add(st)
        stations.append(st)
    await db.flush()

    for idx, st in enumerate(stations):
        drift = 14.2 if st.code == "AS-URB-02" else 2.4
        db.add(
            SensorCalibration(
                station_id=st.id,
                pollutant="pm25",
                slope=1.02 if idx % 2 == 0 else 0.98,
                intercept=0.4,
                drift_pct=drift,
                calibrated_by="MetroLab QA Team",
                calibrated_at=now - timedelta(days=14),
                expires_at=now + timedelta(days=76),
                notes="NIST-traceable gravimetric reference check",
            )
        )
    await db.flush()

    for h in range(23, -1, -1):
        ts = now - timedelta(hours=h)
        for st in stations:
            base = 64.0 if st.zone == "Industrial East" else 31.0 if st.zone == "Downtown Core" else 11.0
            diurnal = 14.0 * max(0.0, sin((24 - h) / 3.8))
            pm25 = round(base + diurnal + (4.0 if h == 0 and st.zone == "Industrial East" else 0.0), 1)
            await ingest_reading(
                db,
                TelemetryIngest(
                    station_code=st.code,
                    recorded_at=ts,
                    pm25=pm25,
                    pm10=round(pm25 * 1.65, 1),
                    no2=round(22.0 + base * 0.6 + diurnal * 0.4, 1),
                    o3=round(34.0 + diurnal * 0.9, 1),
                    co=round(0.6 + base * 0.03, 2),
                    temperature_c=round(16.5 + diurnal * 0.2, 1),
                    humidity_pct=62.0 if st.zone != "Coastal West" else 76.0,
                    source_protocol="mqtt" if st.zone == "Industrial East" else "http",
                ),
                commit=False,
            )
    await db.commit()
