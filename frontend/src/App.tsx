import { useCallback, useEffect, useState } from "react";
import { apiClient } from "./api/client";
import { AlertsPanel } from "./components/AlertsPanel";
import { AqiSummaryBar } from "./components/AqiSummaryBar";
import { CalibrationModal } from "./components/CalibrationModal";
import { HeaderNav } from "./components/HeaderNav";
import { HotspotMap } from "./components/HotspotMap";
import { IngestDrawer } from "./components/IngestDrawer";
import { LoginModal } from "./components/LoginModal";
import { StationTable } from "./components/StationTable";
import { TrendChart } from "./components/TrendChart";
import type {
  AlertItem,
  AuthSession,
  NetworkOverview,
  StationSnapshot,
  TrendPoint,
} from "./types/airsense";

export default function App() {
  const [publicMode, setPublicMode] = useState(false);
  const [overview, setOverview] = useState<NetworkOverview | null>(null);
  const [trends, setTrends] = useState<TrendPoint[]>([]);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [selectedCode, setSelectedCode] = useState<string>("");
  const [session, setSession] = useState<AuthSession | null>(null);
  const [loginOpen, setLoginOpen] = useState(false);
  const [ingestOpen, setIngestOpen] = useState(false);
  const [calStation, setCalStation] = useState<StationSnapshot | null>(null);
  const [error, setError] = useState("");
  const [statusMessage, setStatusMessage] = useState("");

  const refreshData = useCallback(async () => {
    try {
      setError("");
      const [ov, tr, al] = await Promise.all([
        apiClient.getOverview(publicMode),
        apiClient.getTrends(selectedCode || undefined, 24),
        publicMode ? Promise.resolve([]) : apiClient.getAlerts(),
      ]);
      setOverview(ov);
      setTrends(tr);
      setAlerts(al);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load AirSense data");
    }
  }, [publicMode, selectedCode]);

  useEffect(() => {
    refreshData();
  }, [refreshData]);

  async function handleAcknowledge(id: number) {
    if (!session) return;
    await apiClient.acknowledgeAlert(id, session.access_token);
    setStatusMessage(`Alert #${id} acknowledged`);
    refreshData();
  }

  async function handleResolve(id: number) {
    if (!session) return;
    await apiClient.resolveAlert(id, session.access_token);
    setStatusMessage(`Alert #${id} resolved`);
    refreshData();
  }

  return (
    <>
      <a className="skip-link" href="#main-content">Skip to main content</a>
      <HeaderNav
        publicMode={publicMode}
        onToggleMode={setPublicMode}
        session={session}
        onOpenLogin={() => setLoginOpen(true)}
        onOpenIngest={() => setIngestOpen(true)}
        onLogout={() => setSession(null)}
      />

      <main id="main-content" className="container">
        <div aria-live="polite" style={{ minHeight: "1.2rem", marginBottom: "0.4rem", color: "var(--accent)" }}>
          {statusMessage}
        </div>
        {error && (
          <div role="alert" className="panel" style={{ borderColor: "var(--unhealthy)", marginBottom: "1rem" }}>
            {error}
          </div>
        )}

        {!overview ? (
          <div className="panel">Loading environmental telemetry...</div>
        ) : (
          <>
            <AqiSummaryBar overview={overview} />
            <div className="grid-main">
              <div style={{ display: "grid", gap: "1rem" }}>
                <HotspotMap
                  stations={overview.stations}
                  hotspots={overview.hotspots}
                  selectedCode={selectedCode || null}
                  onSelectStation={setSelectedCode}
                />
                <TrendChart points={trends} stationCode={selectedCode || null} />
              </div>
              <div style={{ display: "grid", gap: "1rem", alignContent: "start" }}>
                {!publicMode && (
                  <AlertsPanel
                    alerts={alerts}
                    canAct={Boolean(session)}
                    onAcknowledge={handleAcknowledge}
                    onResolve={handleResolve}
                  />
                )}
                <StationTable
                  stations={overview.stations}
                  selectedCode={selectedCode || null}
                  onSelectStation={setSelectedCode}
                  onOpenCalibration={setCalStation}
                  showQaActions={!publicMode}
                />
              </div>
            </div>
          </>
        )}
      </main>

      <LoginModal open={loginOpen} onClose={() => setLoginOpen(false)} onAuthenticated={setSession} />
      <IngestDrawer
        open={ingestOpen}
        stations={overview?.stations || []}
        token={session?.access_token || null}
        onClose={() => setIngestOpen(false)}
        onIngested={() => {
          setStatusMessage("Telemetry reading ingested and AQI recomputed");
          refreshData();
        }}
      />
      <CalibrationModal
        station={calStation}
        token={session?.access_token || null}
        onClose={() => setCalStation(null)}
        onSaved={() => {
          setStatusMessage("Sensor calibration saved");
          refreshData();
        }}
      />
    </>
  );
}
