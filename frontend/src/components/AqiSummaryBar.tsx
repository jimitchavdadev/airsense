import type { NetworkOverview } from "../types/airsense";

export function aqiColor(aqi: number | null): string {
  if (aqi === null) return "#64748b";
  if (aqi <= 50) return "var(--good)";
  if (aqi <= 100) return "var(--moderate)";
  if (aqi <= 150) return "var(--sensitive)";
  if (aqi <= 200) return "var(--unhealthy)";
  return "var(--very-unhealthy)";
}

export function AqiSummaryBar({ overview }: { overview: NetworkOverview }) {
  const cards = [
    {
      label: "Network Avg AQI",
      value: overview.network_avg_aqi.toFixed(1),
      sub: `Peak ${overview.max_aqi} (${overview.worst_zone || "N/A"})`,
      color: aqiColor(overview.network_avg_aqi),
    },
    {
      label: "Active Stations",
      value: `${overview.active_stations}/${overview.total_stations}`,
      sub: "Live spatial network",
      color: "var(--accent)",
    },
    {
      label: "Hotspot Clusters",
      value: String(overview.hotspots.length),
      sub: "AQI >= 101 spatial zones",
      color: overview.hotspots.length > 0 ? "var(--sensitive)" : "var(--good)",
    },
    {
      label: "Open Alerts",
      value: String(overview.open_alerts),
      sub: `${overview.flagged_readings_24h} QA flags (24h)`,
      color: overview.open_alerts > 0 ? "var(--unhealthy)" : "var(--good)",
    },
  ];

  return (
    <section
      aria-label="Network summary metrics"
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))",
        gap: "0.85rem",
      }}
    >
      {cards.map((c) => (
        <article key={c.label} className="panel">
          <div style={{ fontSize: "0.82rem", color: "var(--text-muted)" }}>{c.label}</div>
          <div style={{ fontSize: "1.85rem", fontWeight: 800, color: c.color, marginTop: "0.15rem" }}>
            {c.value}
          </div>
          <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{c.sub}</div>
        </article>
      ))}
    </section>
  );
}
