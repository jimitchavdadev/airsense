import pytest
from tests.conftest import auth_headers


@pytest.mark.asyncio
async def test_station_creation_geo_filter_and_calibration(client):
    unauth = await client.post(
        "/api/v1/stations",
        json={
            "code": "AS-NEW-01",
            "name": "Port Sensor",
            "zone": "Harbor",
            "latitude": 37.75,
            "longitude": -122.40,
            "sensor_model": "AeroNode-X",
        },
    )
    assert unauth.status_code == 401

    headers = await auth_headers(client, "analyst@airsense.io", "AnalystPass123!")
    created = await client.post(
        "/api/v1/stations",
        headers=headers,
        json={
            "code": "AS-NEW-01",
            "name": "Port Sensor",
            "zone": "Harbor",
            "latitude": 37.75,
            "longitude": -122.40,
            "sensor_model": "AeroNode-X",
        },
    )
    assert created.status_code == 201

    nearby = await client.get(
        "/api/v1/stations?near_lat=37.7685&near_lon=-122.3885&radius_km=5"
    )
    assert nearby.status_code == 200
    codes = [s["code"] for s in nearby.json()]
    assert "AS-TEST-01" in codes
    assert "AS-NEW-01" in codes

    cal = await client.post(
        "/api/v1/stations/AS-NEW-01/calibrations",
        headers=headers,
        json={
            "pollutant": "pm25",
            "slope": 1.05,
            "intercept": -0.5,
            "drift_pct": 1.8,
            "expires_days": 120,
            "notes": "Initial span calibration",
        },
    )
    assert cal.status_code == 201
    assert cal.json()["calibrated_by"] == "Test Analyst"

    cal_list = await client.get("/api/v1/stations/AS-NEW-01/calibrations")
    assert cal_list.status_code == 200
    assert len(cal_list.json()) == 1
