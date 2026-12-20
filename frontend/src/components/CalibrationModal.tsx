import { useEffect, useState } from "react";
import { apiClient } from "../api/client";
import type { CalibrationRecord, StationSnapshot } from "../types/airsense";

interface Props {
  station: StationSnapshot | null;
  token: string | null;
  onClose: () => void;
  onSaved: () => void;
}

export function CalibrationModal({ station, token, onClose, onSaved }: Props) {
  const [history, setHistory] = useState<CalibrationRecord[]>([]);
  const [pollutant, setPollutant] = useState("pm25");
  const [slope, setSlope] = useState("1.00");
  const [intercept, setIntercept] = useState("0.0");
  const [driftPct, setDriftPct] = useState("1.5");
  const [notes, setNotes] = useState("Field span verification");
  const [error, setError] = useState("");

  useEffect(() => {
    if (!station) return;
    apiClient.getCalibrations(station.code).then(setHistory).catch(() => setHistory([]));
  }, [station]);

  if (!station) return null;

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!token || !station) return;
    setError("");
    try {
      await apiClient.createCalibration(
        station.code,
        {
          pollutant,
          slope: Number(slope),
          intercept: Number(intercept),
          drift_pct: Number(driftPct),
          expires_days: 90,
          notes,
        },
        token
      );
      onSaved();
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save calibration");
    }
  }

  return (
    <dialog
      open
      aria-label={`Calibration metadata for ${station.code}`}
      style={{
        position: "fixed",
        inset: 0,
        margin: "auto",
        maxWidth: "520px",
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
        <h2 style={{ margin: 0, fontSize: "1.1rem" }}>Calibration — {station.code}</h2>
        <button type="button" className="btn" onClick={onClose}>Close</button>
      </div>

      <div style={{ marginTop: "0.75rem", fontSize: "0.84rem", color: "var(--text-muted)" }}>
        Recent logs ({history.length}):
        {history.slice(0, 3).map((h) => (
          <div key={h.id} style={{ marginTop: "0.25rem" }}>
            {h.pollutant.toUpperCase()} · slope {h.slope} · intercept {h.intercept} · drift {h.drift_pct}% ({h.calibrated_by})
          </div>
        ))}
      </div>

      {token ? (
        <form onSubmit={handleSubmit} style={{ display: "grid", gap: "0.65rem", marginTop: "1rem" }}>
          <label>
            Pollutant
            <select value={pollutant} onChange={(e) => setPollutant(e.target.value)} style={{ width: "100%", padding: "0.4rem" }}>
              <option value="pm25">PM2.5</option>
              <option value="pm10">PM10</option>
              <option value="no2">NO2</option>
              <option value="o3">O3</option>
              <option value="co">CO</option>
            </select>
          </label>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: "0.5rem" }}>
            <label>Slope<input type="number" step="0.01" value={slope} onChange={(e) => setSlope(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
            <label>Intercept<input type="number" step="0.1" value={intercept} onChange={(e) => setIntercept(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
            <label>Drift %<input type="number" step="0.1" value={driftPct} onChange={(e) => setDriftPct(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
          </div>
          <label>Notes<input type="text" value={notes} onChange={(e) => setNotes(e.target.value)} style={{ width: "100%", padding: "0.4rem" }} /></label>
          {error && <div role="alert" style={{ color: "var(--unhealthy)" }}>{error}</div>}
          <button type="submit" className="btn btn-primary">Record Calibration</button>
        </form>
      ) : (
        <p style={{ color: "var(--text-muted)", marginTop: "1rem" }}>Sign in as operator to record calibration changes.</p>
      )}
    </dialog>
  );
}
