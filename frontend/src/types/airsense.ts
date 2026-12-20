export interface StationSnapshot {
  station_id: number;
  code: string;
  name: string;
  zone: string;
  latitude: number;
  longitude: number;
  status: string;
  latest_aqi: number | null;
  aqi_category: string | null;
  dominant_pollutant: string | null;
  pm25: number | null;
  pm10: number | null;
  no2: number | null;
  quality_flag: string | null;
  last_recorded_at: string | null;
}

export interface HotspotCluster {
  cluster_id: string;
  zone: string;
  center_lat: number;
  center_lon: number;
  radius_km: number;
  station_count: number;
  station_codes: string[];
  max_aqi: number;
  avg_aqi: number;
  severity: string;
}

export interface NetworkOverview {
  total_stations: number;
  active_stations: number;
  flagged_readings_24h: number;
  open_alerts: number;
  network_avg_aqi: number;
  max_aqi: number;
  worst_zone: string | null;
  stations: StationSnapshot[];
  hotspots: HotspotCluster[];
}

export interface TrendPoint {
  bucket: string;
  avg_aqi: number;
  max_aqi: number;
  avg_pm25: number;
  sample_count: number;
}

export interface AlertItem {
  id: number;
  station_id: number;
  station_code: string | null;
  station_name: string | null;
  metric: string;
  measured_value: number;
  threshold_value: number;
  severity: string;
  status: string;
  message: string;
  triggered_at: string;
  acknowledged_by: string | null;
}

export interface CalibrationRecord {
  id: number;
  station_id: number;
  pollutant: string;
  slope: number;
  intercept: number;
  drift_pct: number;
  calibrated_by: string;
  calibrated_at: string;
  expires_at: string;
  notes: string;
}

export interface AuthSession {
  access_token: string;
  role: string;
  email: string;
  full_name: string;
}
