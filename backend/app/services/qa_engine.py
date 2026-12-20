"""Data-quality validation and calibration adjustment engine."""

from datetime import UTC, datetime
from app.models.calibration import SensorCalibration


def apply_calibration(
    raw_values: dict[str, float],
    calibrations: list[SensorCalibration],
) -> tuple[dict[str, float], float]:
    """Apply active slope/intercept calibration and return max drift percentage."""
    adjusted = dict(raw_values)
    max_drift = 0.0
    by_pollutant: dict[str, SensorCalibration] = {}
    for cal in calibrations:
        existing = by_pollutant.get(cal.pollutant)
        if existing is None or cal.calibrated_at > existing.calibrated_at:
            by_pollutant[cal.pollutant] = cal

    for pollutant, cal in by_pollutant.items():
        if pollutant in adjusted:
            adjusted[pollutant] = round(
                max(0.0, adjusted[pollutant] * cal.slope + cal.intercept), 2
            )
            max_drift = max(max_drift, cal.drift_pct)
    return adjusted, max_drift


def evaluate_quality_flag(
    pm25: float,
    pm10: float,
    humidity_pct: float,
    calibrations: list[SensorCalibration],
    previous_pm25: float | None,
    now: datetime | None = None,
) -> str:
    """Assign deterministic QA flag based on physical bounds, spikes, and calibration status."""
    ref_time = now or datetime.now(UTC)

    # Physical impossibility: PM2.5 cannot substantially exceed PM10 (beyond 15% sensor noise)
    if pm10 > 0 and pm25 > pm10 * 1.15 and (pm25 - pm10) > 10.0:
        return "SENSOR_FAULT"

    # Extreme humidity optical sensor interference (>95% RH often biases laser scattering)
    if humidity_pct >= 96.0 and pm25 > 100.0:
        return "HUMIDITY_INTERFERENCE"

    # Rapid anomalous step-change spike (>140 ug/m3 delta in single interval)
    if previous_pm25 is not None and abs(pm25 - previous_pm25) > 140.0:
        return "OUTLIER_SPIKE"

    # Calibration expiry or drift check
    for cal in calibrations:
        exp = cal.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=UTC)
        if exp < ref_time or cal.drift_pct >= 12.0:
            return "CALIBRATION_DRIFT"

    return "VALID"
