import { useState } from "react";
import { apiClient } from "../api/client";
import type { AuthSession } from "../types/airsense";

interface Props {
  open: boolean;
  onClose: () => void;
  onAuthenticated: (session: AuthSession) => void;
}

export function LoginModal({ open, onClose, onAuthenticated }: Props) {
  const [email, setEmail] = useState("analyst@airsense.io");
  const [password, setPassword] = useState("AnalystPass123!");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (!open) return null;

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const session = await apiClient.login(email, password);
      onAuthenticated(session);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <dialog
      open
      aria-label="Operator authentication"
      style={{
        position: "fixed",
        inset: 0,
        margin: "auto",
        maxWidth: "400px",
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
        <h2 style={{ margin: 0, fontSize: "1.1rem" }}>Operator Sign In</h2>
        <button type="button" className="btn" onClick={onClose}>Close</button>
      </div>
      <form onSubmit={submit} style={{ display: "grid", gap: "0.75rem", marginTop: "0.9rem" }}>
        <label>
          Email
          <input
            type="email"
            required
            autoComplete="username"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            style={{ width: "100%", padding: "0.45rem" }}
          />
        </label>
        <label>
          Password
          <input
            type="password"
            required
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={{ width: "100%", padding: "0.45rem" }}
          />
        </label>
        {error && <div role="alert" style={{ color: "var(--unhealthy)" }}>{error}</div>}
        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? "Signing in..." : "Sign In"}
        </button>
      </form>
    </dialog>
  );
}
