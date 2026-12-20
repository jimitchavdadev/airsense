"""EPA Air Quality Index (AQI) calculation engine."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AqiResult:
    aqi: int
    category: str
    dominant_pollutant: str


# Breakpoints: (c_low, c_high, i_low, i_high)
PM25_BREAKPOINTS = [
    (0.0, 9.0, 0, 50),
    (9.1, 35.4, 51, 100),
    (35.5, 55.4, 101, 150),
    (55.5, 125.4, 151, 200),
    (125.5, 225.4, 201, 300),
    (225.5, 500.4, 301, 500),
]

PM10_BREAKPOINTS = [
    (0.0, 54.0, 0, 50),
    (55.0, 154.0, 51, 100),
    (155.0, 254.0, 101, 150),
    (255.0, 354.0, 151, 200),
    (355.0, 424.0, 201, 300),
    (425.0, 604.0, 301, 500),
]

NO2_BREAKPOINTS = [
    (0.0, 53.0, 0, 50),
    (54.0, 100.0, 51, 100),
    (101.0, 360.0, 101, 150),
    (361.0, 649.0, 151, 200),
    (650.0, 1249.0, 201, 300),
    (1250.0, 2049.0, 301, 500),
]

O3_BREAKPOINTS = [
    (0.0, 54.0, 0, 50),
    (55.0, 70.0, 51, 100),
    (71.0, 85.0, 101, 150),
    (86.0, 105.0, 151, 200),
    (106.0, 200.0, 201, 300),
]

CO_BREAKPOINTS = [
    (0.0, 4.4, 0, 50),
    (4.5, 9.4, 51, 100),
    (9.5, 12.4, 101, 150),
    (12.5, 15.4, 151, 200),
    (15.5, 30.4, 201, 300),
    (30.5, 50.4, 301, 500),
]


def _sub_index(conc: float, table: list[tuple[float, float, int, int]]) -> int:
    val = max(0.0, conc)
    for c_lo, c_hi, i_lo, i_hi in table:
        if val <= c_hi:
            if c_hi == c_lo:
                return i_hi
            scaled = ((i_hi - i_lo) / (c_hi - c_lo)) * (max(val, c_lo) - c_lo) + i_lo
            return round(scaled)
    return 500


def classify_aqi(aqi: int) -> str:
    if aqi <= 50:
        return "Good"
    if aqi <= 100:
        return "Moderate"
    if aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    if aqi <= 200:
        return "Unhealthy"
    if aqi <= 300:
        return "Very Unhealthy"
    return "Hazardous"


def compute_aqi(
    pm25: float,
    pm10: float,
    no2: float,
    o3: float,
    co: float,
) -> AqiResult:
    sub_indices = {
        "pm25": _sub_index(round(pm25, 1), PM25_BREAKPOINTS),
        "pm10": _sub_index(round(pm10, 0), PM10_BREAKPOINTS),
        "no2": _sub_index(round(no2, 0), NO2_BREAKPOINTS),
        "o3": _sub_index(round(o3, 0), O3_BREAKPOINTS),
        "co": _sub_index(round(co, 1), CO_BREAKPOINTS),
    }
    dominant = max(sub_indices, key=lambda k: sub_indices[k])
    overall = sub_indices[dominant]
    return AqiResult(aqi=overall, category=classify_aqi(overall), dominant_pollutant=dominant)
