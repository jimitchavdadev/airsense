import type { HotspotCluster, StationSnapshot } from "../types/airsense";
import { aqiColor } from "./AqiSummaryBar";

interface Props {
  stations: StationSnapshot[];
  hotspots: HotspotCluster[];
  selectedCode: string | null;
  onSelectStation: (code: string) => void;
}

export function HotspotMap({ stations, hotspots, selectedCode, onSelectStation }: Props) {
  if (stations.length === 0) {
    return <div className="panel">No stations available in this view.</div>;
  }

  const lats = stations.map((s) => s.latitude);
  const lons = stations.map((s) => s.longitude);
  const minLat = Math.min(...lats) - 0.015;
  const maxLat = Math.max(...lats) + 0.015;
  const minLon = Math.min(...lons) - 0.015;
  const maxLon = Math.max(...lons) + 0.015;

  const projectX = (lon: number) =>
    40 + ((lon - minLon) / Math.max(0.001, maxLon - minLon)) * 520;
  const projectY = (lat: number) =>
    280 - ((lat - minLat) / Math.max(0.001, maxLat - minLat)) * 240;

  return (
    <section className="panel" aria-label="Pollution hotspot spatial map">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.6rem" }}>
        <h2 style={{ margin: 0, fontSize: "1.05rem" }}>Spatial Hotspot Map</h2>
        <span style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
          {hotspots.length} active cluster(s)
        </span>
      </div>

      <svg
        viewBox="0 0 600 320"
        role="img"
        aria-label="Geospatial map of monitoring stations and pollution hotspots"
        style={{
          width: "100%",
          height: "280px",
          background: "#091014",
          borderRadius: "8px",
          border: "1px solid var(--border)",
        }}
      >
        {hotspots.map((hs) => {
          const cx = projectX(hs.center_lon);
          const cy = projectY(hs.center_lat);
          return (
            <g key={hs.cluster_id}>
              <circle
                cx={cx}
                cy={cy}
                r={Math.min(72, Math.max(32, hs.radius_km * 12))}
                fill={hs.severity === "critical" ? "rgba(239,68,68,0.22)" : "rgba(249,115,22,0.2)"}
                stroke={hs.severity === "critical" ? "#ef4444" : "#f97316"}
                strokeWidth="1.5"
                strokeDasharray="4 3"
              />
              <text x={cx} y={cy - 26} textAnchor="middle" fill="#fed7aa" fontSize="10" fontWeight="700">
                {hs.zone} (Max AQI {hs.max_aqi})
              </text>
            </g>
          );
        })}

        {stations.map((st) => {
          const x = projectX(st.longitude);
          const y = projectY(st.latitude);
          const isSelected = st.code === selectedCode;
          const color = aqiColor(st.latest_aqi);
          return (
            <g
              key={st.code}
              style={{ cursor: "pointer" }}
              tabIndex={0}
              role="button"
              aria-label={`Select station ${st.code}, AQI ${st.latest_aqi ?? "unknown"}`}
              onClick={() => onSelectStation(st.code)}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  onSelectStation(st.code);
                }
              }}
            >
              <circle
                cx={x}
                cy={y}
                r={isSelected ? 11 : 8}
                fill={color}
                stroke={isSelected ? "#ffffff" : "#0b1215"}
                strokeWidth={isSelected ? 3 : 2}
              />
              <text x={x + 12} y={y + 4} fill="#e2e8f0" fontSize="11" fontWeight="600">
                {st.code} ({st.latest_aqi ?? "--"})
              </text>
            </g>
          );
        })}
      </svg>
    </section>
  );
}
