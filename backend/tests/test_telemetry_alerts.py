import pytest
from tests.conftest import auth_headers


@pytest.mark.asyncio
async def test_telemetry_ingestion_triggers_alert_and_lifecycle(client):
    headers = await auth_headers(client, "analyst@airsense.io", "AnalystPass123!")

    # Unknown station -> 404
    missing = await client.post(
        "/api/v1/telemetry",
        headers=headers,
        json={
            "station_code": "AS-UNKNOWN",
            "pm25": 20.0,
            "pm10": 40.0,
            "no2": 20.0,
            "o3": 30.0,
            "co": 0.5,
            "temperature_c": 20.0,
            "humidity_pct": 55.0,
        },
    )
    assert missing.status_code == 404

    # High PM2.5 -> triggers AQI >= 150 alert
    high = await client.post(
        "/api/v1/telemetry",
        headers=headers,
        json={
            "station_code": "AS-TEST-01",
            "pm25": 88.0,
            "pm10": 135.0,
            "no2": 45.0,
            "o3": 42.0,
            "co": 1.1,
            "temperature_c": 22.0,
            "humidity_pct": 58.0,
            "source_protocol": "mqtt",
        },
    )
    assert high.status_code == 201
    assert high.json()["aqi"] >= 151
    assert high.json()["quality_flag"] == "VALID"

    alerts = await client.get("/api/v1/alerts")
    assert alerts.status_code == 200
    assert len(alerts.json()) == 1
    alert_id = alerts.json()[0]["id"]
    assert alerts.json()[0]["status"] == "open"

    ack = await client.post(f"/api/v1/alerts/{alert_id}/acknowledge", headers=headers)
    assert ack.status_code == 200
    assert ack.json()["status"] == "acknowledged"

    res = await client.post(f"/api/v1/alerts/{alert_id}/resolve", headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "resolved"


@pytest.mark.asyncio
async def test_batch_ingest_and_admin_only_rule_creation(client):
    analyst_headers = await auth_headers(client, "analyst@airsense.io", "AnalystPass123!")
    forbidden = await client.post(
        "/api/v1/alerts/rules",
        headers=analyst_headers,
        json={"name": "PM10 Cap", "metric": "pm10", "threshold_value": 150.0},
    )
    assert forbidden.status_code == 403

    admin_headers = await auth_headers(client, "admin@airsense.io", "AdminPass123!")
    ok_rule = await client.post(
        "/api/v1/alerts/rules",
        headers=admin_headers,
        json={"name": "PM10 Cap", "metric": "pm10", "threshold_value": 150.0},
    )
    assert ok_rule.status_code == 201

    batch = await client.post(
        "/api/v1/telemetry/batch",
        headers=analyst_headers,
        json={
            "readings": [
                {
                    "station_code": "AS-TEST-01",
                    "pm25": 12.0,
                    "pm10": 25.0,
                    "no2": 18.0,
                    "o3": 30.0,
                    "co": 0.4,
                    "temperature_c": 19.0,
                    "humidity_pct": 60.0,
                },
                {
                    "station_code": "AS-TEST-01",
                    "pm25": 95.0,
                    "pm10": 40.0,
                    "no2": 18.0,
                    "o3": 30.0,
                    "co": 0.4,
                    "temperature_c": 19.0,
                    "humidity_pct": 60.0,
                },
            ]
        },
    )
    assert batch.status_code == 201
    assert batch.json()["ingested_count"] == 2
    assert batch.json()["flagged_count"] == 1
