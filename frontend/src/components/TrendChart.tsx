import type { TrendPoint } from "../types/airsense";

interface Props {
  points: TrendPoint[];
  stationCode: string | null;
}

export function TrendChart({ points, stationCode }: Props) {
  const title = stationCode ? `24h AQI Trend — ${stationCode}` : "24h Network AQI Trend";
  if (points.length === 0) {
    return (
      <section className="panel" aria-label={title}>
        <h2 style={{ margin: "0 0 0.5rem", fontSize: "1.05rem" }}>{title}</h2>
        <p style={{ color: "var(--text-muted)" }}>No telemetry points recorded in this window.</p>
      </section>
    );
  }

  const maxAqi = Math.max(150, ...points.map((p) => p.max_aqi));
  const width = 560;
  const height = 220;
  const stepX = points.length > 1 ? (width - 60) / (points.length - 1) : 0;

  const avgPath = points
    .map((p, i) => {
      const x = 40 + i * stepX;
      const y = height - 25 - (p.avg_aqi / maxAqi) * (height - 45);
      return `${i === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");

  return (
    <section className="panel" aria-label={title}>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "0.5rem" }}>
        <h2 style={{ margin: 0, fontSize: "1.05rem" }}>{title}</h2>
        <span style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
          {points.length} hourly buckets
        </span>
      </div>
      <svg
        viewBox={`0 0 ${width} ${height}`}
        role="img"
        aria-label={`Line chart for ${title}`}
        style={{ width: "100%", height: "210px", background: "#091014", borderRadius: "8px" }}
      >
        <line x1="40" y1="20" x2="40" y2={height - 25} stroke="#334155" />
        <line x1="40" y1={height - 25} x2={width - 15} y2={height - 25} stroke="#334155" />
        <path d={avgPath} fill="none" stroke="var(--accent)" strokeWidth="2.5" />
        {points.map((p, i) => {
          const x = 40 + i * stepX;
          const y = height - 25 - (p.avg_aqi / maxAqi) * (height - 45);
          return <circle key={p.bucket} cx={x} cy={y} r="3.5" fill="var(--accent)" />;
        })}
        <text x="8" y="28" fill="#94a3b8" fontSize="10">{maxAqi}</text>
        <text x="16" y={height - 25} fill="#94a3b8" fontSize="10">0</text>
      </svg>
    </section>
  );
}
