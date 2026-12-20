import { useState } from "react";
import { apiClient } from "../api/client";
import type { StationSnapshot } from "../types/airsense";

interface Props {
  open: boolean;
  stations: StationSnapshot[];
  token: string | null;
  onClose: () => void;
  onIngested: () => void;
}

export function IngestDrawer({ open, stations, token, onClose, onIngested }: Props) {
  const [stationCode, setStationCode] = useState(stations[0]?.code || "AS-IND-01");
  const [pm25, setPm25] = useState("74.0");
  const [pm10, setPm10] = useState("118.0");
  const [no2, setNo2] = useState("44.0");
  const [o3, setO3] = useState("38.0");
  const [co, setCo] = useState("1.4");
  const [humidity, setHumidity] = useState("58.0");
  const [error, setError] = useState("");

  if (!open) return null;

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!token) return;
    setError("");
    try {
      await apiClient.ingestTelemetry(
        {
          station_code: stationCode,
          pm25: Number(pm25),
          pm10: Number(pm10),
          no2: Number(no2),
          o3: Number(o3),
          co: Number(co),
          temperature_c: 22.5,
          humidity_pct: Number(humidity),
          source_protocol: "http",
        },
        token
      );
      onIngested();
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to ingest reading");
    }
  }

  return (
    <dialog
      open
      aria-label="Ingest live telemetry reading"
      style={{
        position: "fixed",
        inset: 0,
        margin: "auto",
        maxWidth: "460px",
        width: "92%",
        background: "var(--surface)",
        color: "var(--text)",
        border: "1px solid var(--border)",
        borderRadius: "12px",
        padding: "1.25rem",
        zIndex: 50,
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2 style={{ margin: 0, fontSize: "1.1rem" }}>Ingest Sensor Reading</h2>
        <button type="button" className="btn" onClick={onClose}>Close</button>
      </div>
      <form onSubmit={submit} style={{ display: "grid", gap: "0.65rem", marginTop: "0.9rem" }}>
        <label>
          Station
          <select value={stationCode} onChange={(e) => setStationCode(e.target.value)} style={{ width: "100%", padding: "0.4rem" }}>
            {stations.map((s) => (
              <option key={s.code} value={s.code}>{s.code} — {s.name}</option>
            ))}
          </select>
        </label>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.5rem" }}>
          <label>PM2.5 (µg/m³)<input type="number" step="0.1" value={pm25} onChange={(e) => setPm25(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
          <label>PM10 (µg/m³)<input type="number" step="0.1" value={pm10} onChange={(e) => setPm10(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
          <label>NO2 (ppb)<input type="number" step="0.1" value={no2} onChange={(e) => setNo2(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
          <label>O3 (ppb)<input type="number" step="0.1" value={o3} onChange={(e) => setO3(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
          <label>CO (ppm)<input type="number" step="0.1" value={co} onChange={(e) => setCo(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
          <label>Humidity %<input type="number" step="0.1" value={humidity} onChange={(e) => setHumidity(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
        </div>
        {error && <div role="alert" style={{ color: "var(--unhealthy)" }}>{error}</div>}
        <button type="submit" className="btn btn-primary">Submit Telemetry</button>
      </form>
    </dialog>
  );
}
