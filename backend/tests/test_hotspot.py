from app.schemas.analytics import StationSnapshot
from app.services.hotspot import detect_hotspots, haversine_km


def test_haversine_distance():
    dist = haversine_km(37.7685, -122.3885, 37.7812, -122.3991)
    assert 1.4 < dist < 2.1


def test_detect_hotspots_clusters_nearby_elevated_stations():
    snapshots = [
        StationSnapshot(
            station_id=1,
            code="S1",
            name="One",
            zone="Industrial East",
            latitude=37.7685,
            longitude=-122.3885,
            status="active",
            latest_aqi=165,
            aqi_category="Unhealthy",
            dominant_pollutant="pm25",
            pm25=70.0,
            pm10=110.0,
            no2=40.0,
            quality_flag="VALID",
            last_recorded_at=None,
        ),
        StationSnapshot(
            station_id=2,
            code="S2",
            name="Two",
            zone="Industrial East",
            latitude=37.7795,
            longitude=-122.3955,
            status="active",
            latest_aqi=138,
            aqi_category="Unhealthy for Sensitive Groups",
            dominant_pollutant="pm25",
            pm25=50.0,
            pm10=80.0,
            no2=35.0,
            quality_flag="VALID",
            last_recorded_at=None,
        ),
        StationSnapshot(
            station_id=3,
            code="S3",
            name="Clean",
            zone="Coastal West",
            latitude=37.7598,
            longitude=-122.4951,
            status="active",
            latest_aqi=35,
            aqi_category="Good",
            dominant_pollutant="pm25",
            pm25=6.0,
            pm10=15.0,
            no2=10.0,
            quality_flag="VALID",
            last_recorded_at=None,
        ),
    ]
    clusters = detect_hotspots(snapshots)
    assert len(clusters) == 1
    assert clusters[0].station_count == 2
    assert set(clusters[0].station_codes) == {"S1", "S2"}
    assert clusters[0].max_aqi == 165
    assert clusters[0].severity == "high"
