import { AlertTriangle, CheckCircle2 } from "lucide-react";
import type { AlertItem } from "../types/airsense";

interface Props {
  alerts: AlertItem[];
  canAct: boolean;
  onAcknowledge: (id: number) => void;
  onResolve: (id: number) => void;
}

export function AlertsPanel({ alerts, canAct, onAcknowledge, onResolve }: Props) {
  return (
    <section className="panel" aria-label="Threshold alerts">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.75rem" }}>
        <h2 style={{ margin: 0, fontSize: "1.05rem", display: "flex", alignItems: "center", gap: "0.4rem" }}>
          <AlertTriangle size={18} color="var(--sensitive)" aria-hidden="true" />
          Threshold Alerts
        </h2>
        <span style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
          {alerts.filter((a) => a.status !== "resolved").length} active
        </span>
      </div>

      {alerts.length === 0 ? (
        <div style={{ color: "var(--text-muted)", fontSize: "0.9rem" }}>
          <CheckCircle2 size={16} style={{ verticalAlign: "middle", marginRight: 6 }} aria-hidden="true" />
          All stations within safe pollutant thresholds.
        </div>
      ) : (
        <ul style={{ listStyle: "none", margin: 0, padding: 0, display: "grid", gap: "0.6rem" }}>
          {alerts.slice(0, 8).map((a) => (
            <li
              key={a.id}
              style={{
                background: "var(--surface-elevated)",
                border: "1px solid var(--border)",
                borderRadius: "8px",
                padding: "0.65rem 0.8rem",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", gap: "0.5rem" }}>
                <strong>{a.station_code || `Station #${a.station_id}`}</strong>
                <span
                  className="badge"
                  style={{
                    background: a.status === "resolved" ? "#14532d" : a.severity === "critical" ? "#7f1d1d" : "#7c2d12",
                    color: "#f8fafc",
                  }}
                >
                  {a.severity.toUpperCase()} · {a.status}
                </span>
              </div>
              <div style={{ fontSize: "0.84rem", color: "var(--text-muted)", marginTop: "0.2rem" }}>
                {a.message}
              </div>
              {canAct && a.status !== "resolved" && (
                <div style={{ display: "flex", gap: "0.45rem", marginTop: "0.5rem" }}>
                  {a.status === "open" && (
                    <button type="button" className="btn" onClick={() => onAcknowledge(a.id)}>
                      Acknowledge
                    </button>
                  )}
                  <button type="button" className="btn btn-primary" onClick={() => onResolve(a.id)}>
                    Resolve
                  </button>
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
