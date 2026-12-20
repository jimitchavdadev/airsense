import type {
  AlertItem,
  AuthSession,
  CalibrationRecord,
  NetworkOverview,
  TrendPoint,
} from "../types/airsense";

const BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8101/api/v1";

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const res = await fetch(`${BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json() as Promise<T>;
}

export const apiClient = {
  getOverview: (publicOnly: boolean) =>
    request<NetworkOverview>(publicOnly ? "/public/overview" : "/analytics/overview"),
  getTrends: (stationCode?: string, hours = 24) => {
    const qs = new URLSearchParams({ hours: String(hours) });
    if (stationCode) qs.set("station_code", stationCode);
    return request<TrendPoint[]>(`/analytics/trends?${qs.toString()}`);
  },
  getAlerts: () => request<AlertItem[]>("/alerts"),
  acknowledgeAlert: (id: number, token: string) =>
    request<AlertItem>(`/alerts/${id}/acknowledge`, { method: "POST" }, token),
  resolveAlert: (id: number, token: string) =>
    request<AlertItem>(`/alerts/${id}/resolve`, { method: "POST" }, token),
  getCalibrations: (code: string) =>
    request<CalibrationRecord[]>(`/stations/${code}/calibrations`),
  createCalibration: (
    code: string,
    payload: {
      pollutant: string;
      slope: number;
      intercept: number;
      drift_pct: number;
      expires_days: number;
      notes: string;
    },
    token: string
  ) =>
    request<CalibrationRecord>(
      `/stations/${code}/calibrations`,
      { method: "POST", body: JSON.stringify(payload) },
      token
    ),
  ingestTelemetry: (
    payload: {
      station_code: string;
      pm25: number;
      pm10: number;
      no2: number;
      o3: number;
      co: number;
      temperature_c: number;
      humidity_pct: number;
      source_protocol: string;
    },
    token: string
  ) =>
    request(
      "/telemetry",
      { method: "POST", body: JSON.stringify(payload) },
      token
    ),
  login: (email: string, password: string) =>
    request<AuthSession>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
};
