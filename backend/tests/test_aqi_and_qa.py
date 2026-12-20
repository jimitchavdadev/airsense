from datetime import UTC, datetime, timedelta
from app.models.calibration import SensorCalibration
from app.services.aqi import classify_aqi, compute_aqi
from app.services.qa_engine import apply_calibration, evaluate_quality_flag


def test_compute_aqi_good_and_unhealthy():
    good = compute_aqi(pm25=5.0, pm10=18.0, no2=12.0, o3=25.0, co=0.4)
    assert 0 <= good.aqi <= 50
    assert good.category == "Good"

    unhealthy = compute_aqi(pm25=90.0, pm10=130.0, no2=40.0, o3=35.0, co=1.2)
    assert 151 <= unhealthy.aqi <= 200
    assert unhealthy.category == "Unhealthy"
    assert unhealthy.dominant_pollutant == "pm25"


def test_classify_aqi_boundaries():
    assert classify_aqi(50) == "Good"
    assert classify_aqi(51) == "Moderate"
    assert classify_aqi(101) == "Unhealthy for Sensitive Groups"
    assert classify_aqi(151) == "Unhealthy"
    assert classify_aqi(201) == "Very Unhealthy"
    assert classify_aqi(305) == "Hazardous"


def test_calibration_and_qa_flags():
    now = datetime.now(UTC)
    cal = SensorCalibration(
        station_id=1,
        pollutant="pm25",
        slope=1.1,
        intercept=2.0,
        drift_pct=3.0,
        calibrated_by="QA Lab",
        calibrated_at=now - timedelta(days=1),
        expires_at=now + timedelta(days=30),
        notes="ok",
    )
    adjusted, max_drift = apply_calibration({"pm25": 20.0, "pm10": 40.0}, [cal])
    assert adjusted["pm25"] == 24.0
    assert max_drift == 3.0

    assert (
        evaluate_quality_flag(24.0, 40.0, 60.0, [cal], previous_pm25=22.0, now=now)
        == "VALID"
    )
    assert (
        evaluate_quality_flag(85.0, 40.0, 60.0, [cal], previous_pm25=22.0, now=now)
        == "SENSOR_FAULT"
    )
    assert (
        evaluate_quality_flag(180.0, 220.0, 60.0, [cal], previous_pm25=20.0, now=now)
        == "OUTLIER_SPIKE"
    )
    assert (
        evaluate_quality_flag(115.0, 140.0, 97.5, [cal], previous_pm25=110.0, now=now)
        == "HUMIDITY_INTERFERENCE"
    )

    expired = SensorCalibration(
        station_id=1,
        pollutant="pm25",
        slope=1.0,
        intercept=0.0,
        drift_pct=15.0,
        calibrated_by="QA Lab",
        calibrated_at=now - timedelta(days=100),
        expires_at=now - timedelta(days=1),
        notes="expired",
    )
    assert (
        evaluate_quality_flag(25.0, 45.0, 50.0, [expired], previous_pm25=24.0, now=now)
        == "CALIBRATION_DRIFT"
    )
