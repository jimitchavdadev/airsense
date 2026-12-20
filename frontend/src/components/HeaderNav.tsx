import { Wind, ShieldCheck, LogOut, Activity, Radio } from "lucide-react";
import type { AuthSession } from "../types/airsense";

interface Props {
  publicMode: boolean;
  onToggleMode: (pub: boolean) => void;
  session: AuthSession | null;
  onOpenLogin: () => void;
  onOpenIngest: () => void;
  onLogout: () => void;
}

export function HeaderNav({
  publicMode,
  onToggleMode,
  session,
  onOpenLogin,
  onOpenIngest,
  onLogout,
}: Props) {
  return (
    <header
      style={{
        borderBottom: "1px solid var(--border)",
        background: "var(--surface)",
      }}
    >
      <div
        className="container"
        style={{
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "0.75rem",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: "0.65rem" }}>
          <Wind size={24} color="var(--accent)" aria-hidden="true" />
          <div>
            <strong style={{ fontSize: "1.1rem" }}>AirSense</strong>
            <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
              Pollution Intelligence Network
            </div>
          </div>
        </div>

        <nav aria-label="Dashboard mode" style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
          <button
            type="button"
            className={`btn ${!publicMode ? "btn-primary" : ""}`}
            onClick={() => onToggleMode(false)}
          >
            <Activity size={16} aria-hidden="true" />
            Operator View
          </button>
          <button
            type="button"
            className={`btn ${publicMode ? "btn-primary" : ""}`}
            onClick={() => onToggleMode(true)}
          >
            Public Portal
          </button>
          {session ? (
            <>
              <button type="button" className="btn" onClick={onOpenIngest}>
                <Radio size={16} aria-hidden="true" />
                Ingest Reading
              </button>
              <span
                className="badge"
                style={{ background: "#134e4a", color: "#99f6e4", paddingInline: "0.7rem" }}
              >
                <ShieldCheck size={14} style={{ marginRight: 4 }} aria-hidden="true" />
                {session.full_name} ({session.role})
              </span>
              <button type="button" className="btn" onClick={onLogout} aria-label="Sign out">
                <LogOut size={16} aria-hidden="true" />
                Sign out
              </button>
            </>
          ) : (
            <button type="button" className="btn btn-primary" onClick={onOpenLogin}>
              Operator Sign In
            </button>
          )}
        </nav>
      </div>
    </header>
  );
}
