"""Spatial hotspot clustering using Haversine proximity."""

from math import atan2, cos, radians, sin, sqrt
from app.schemas.analytics import HotspotCluster, StationSnapshot


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    earth_r = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    )
    return 2 * earth_r * atan2(sqrt(a), sqrt(1 - a))


def detect_hotspots(
    snapshots: list[StationSnapshot],
    aqi_threshold: int = 101,
    cluster_radius_km: float = 8.0,
) -> list[HotspotCluster]:
    """Group nearby elevated-AQI stations into spatial pollution hotspot clusters."""
    elevated = [
        s for s in snapshots if s.latest_aqi is not None and s.latest_aqi >= aqi_threshold
    ]
    visited: set[int] = set()
    clusters: list[HotspotCluster] = []

    for idx, seed in enumerate(elevated):
        if seed.station_id in visited:
            continue
        queue = [seed]
        group: list[StationSnapshot] = []
        visited.add(seed.station_id)

        while queue:
            current = queue.pop(0)
            group.append(current)
            for candidate in elevated:
                if candidate.station_id in visited:
                    continue
                dist = haversine_km(
                    current.latitude,
                    current.longitude,
                    candidate.latitude,
                    candidate.longitude,
                )
                if dist <= cluster_radius_km:
                    visited.add(candidate.station_id)
                    queue.append(candidate)

        c_lat = sum(s.latitude for s in group) / len(group)
        c_lon = sum(s.longitude for s in group) / len(group)
        max_dist = max(
            (haversine_km(c_lat, c_lon, s.latitude, s.longitude) for s in group),
            default=1.0,
        )
        max_aqi = max(s.latest_aqi or 0 for s in group)
        avg_aqi = round(sum(s.latest_aqi or 0 for s in group) / len(group), 1)
        severity = "critical" if max_aqi >= 201 else "high" if max_aqi >= 151 else "moderate"

        clusters.append(
            HotspotCluster(
                cluster_id=f"hs-{idx + 1}",
                zone=group[0].zone,
                center_lat=round(c_lat, 5),
                center_lon=round(c_lon, 5),
                radius_km=round(max(max_dist + 0.8, 1.2), 2),
                station_count=len(group),
                station_codes=[s.code for s in group],
                max_aqi=max_aqi,
                avg_aqi=avg_aqi,
                severity=severity,
            )
        )

    clusters.sort(key=lambda c: c.max_aqi, reverse=True)
    return clusters
