import pytest
from tests.conftest import auth_headers


@pytest.mark.asyncio
async def test_health_public_overview_trends_and_metrics(client):
    health = await client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    headers = await auth_headers(client, "analyst@airsense.io", "AnalystPass123!")
    await client.post(
        "/api/v1/telemetry",
        headers=headers,
        json={
            "station_code": "AS-TEST-01",
            "pm25": 68.0,
            "pm10": 110.0,
            "no2": 32.0,
            "o3": 40.0,
            "co": 0.8,
            "temperature_c": 21.0,
            "humidity_pct": 62.0,
        },
    )
    await client.post(
        "/api/v1/telemetry",
        headers=headers,
        json={
            "station_code": "AS-PRIV-01",
            "pm25": 72.0,
            "pm10": 115.0,
            "no2": 34.0,
            "o3": 42.0,
            "co": 0.9,
            "temperature_c": 21.5,
            "humidity_pct": 61.0,
        },
    )

    pub = await client.get("/api/v1/public/overview")
    assert pub.status_code == 200
    pub_codes = [s["code"] for s in pub.json()["stations"]]
    assert "AS-TEST-01" in pub_codes
    assert "AS-PRIV-01" not in pub_codes

    full = await client.get("/api/v1/analytics/overview")
    assert full.status_code == 200
    assert full.json()["total_stations"] == 2
    assert len(full.json()["hotspots"]) == 1

    trends = await client.get("/api/v1/analytics/trends?station_code=AS-TEST-01&hours=24")
    assert trends.status_code == 200
    assert len(trends.json()) >= 1

    metrics = await client.get("/metrics")
    assert metrics.status_code == 200
    assert "airsense_telemetry_ingested_total" in metrics.text
