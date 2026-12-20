import { SlidersHorizontal } from "lucide-react";
import type { StationSnapshot } from "../types/airsense";
import { aqiColor } from "./AqiSummaryBar";

interface Props {
  stations: StationSnapshot[];
  selectedCode: string | null;
  onSelectStation: (code: string) => void;
  onOpenCalibration: (station: StationSnapshot) => void;
  showQaActions: boolean;
}

export function StationTable({
  stations,
  selectedCode,
  onSelectStation,
  onOpenCalibration,
  showQaActions,
}: Props) {
  return (
    <section className="panel" aria-label="Monitoring stations inventory">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.65rem" }}>
        <h2 style={{ margin: 0, fontSize: "1.05rem" }}>Monitoring Stations & QA Status</h2>
        {selectedCode && (
          <button type="button" className="btn" onClick={() => onSelectStation("")}>
            Show Network Average
          </button>
        )}
      </div>

      <div style={{ overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.88rem" }}>
          <thead>
            <tr style={{ textAlign: "left", borderBottom: "1px solid var(--border)", color: "var(--text-muted)" }}>
              <th style={{ padding: "0.5rem" }}>Code</th>
              <th style={{ padding: "0.5rem" }}>Station / Zone</th>
              <th style={{ padding: "0.5rem" }}>AQI</th>
              <th style={{ padding: "0.5rem" }}>PM2.5</th>
              <th style={{ padding: "0.5rem" }}>QA Flag</th>
              {showQaActions && <th style={{ padding: "0.5rem" }}>Calibration</th>}
            </tr>
          </thead>
          <tbody>
            {stations.map((s) => (
              <tr
                key={s.code}
                style={{
                  borderBottom: "1px solid var(--border)",
                  background: s.code === selectedCode ? "rgba(45,212,191,0.08)" : "transparent",
                }}
              >
                <td style={{ padding: "0.5rem", fontWeight: 700 }}>
                  <button
                    type="button"
                    className="btn"
                    style={{ padding: "0.2rem 0.5rem", minHeight: "28px" }}
                    onClick={() => onSelectStation(s.code)}
                  >
                    {s.code}
                  </button>
                </td>
                <td style={{ padding: "0.5rem" }}>
                  <div>{s.name}</div>
                  <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{s.zone}</div>
                </td>
                <td style={{ padding: "0.5rem", fontWeight: 800, color: aqiColor(s.latest_aqi) }}>
                  {s.latest_aqi ?? "--"} ({s.aqi_category || "N/A"})
                </td>
                <td style={{ padding: "0.5rem" }}>{s.pm25 != null ? `${s.pm25} µg/m³` : "--"}</td>
                <td style={{ padding: "0.5rem" }}>
                  <span
                    className="badge"
                    style={{
                      background: s.quality_flag === "VALID" ? "#14532d" : "#78350f",
                      color: "#f8fafc",
                    }}
                  >
                    {s.quality_flag || "NO_DATA"}
                  </span>
                </td>
                {showQaActions && (
                  <td style={{ padding: "0.5rem" }}>
                    <button
                      type="button"
                      className="btn"
                      onClick={() => onOpenCalibration(s)}
                      aria-label={`Calibrate ${s.code}`}
                    >
                      <SlidersHorizontal size={14} aria-hidden="true" />
                      Calibrate
                    </button>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
