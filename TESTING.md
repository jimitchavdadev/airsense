# AirSense — Testing Strategy & Evidence

## Test Pyramid

1. **Backend Unit & API Integration Tests (`backend/tests/`)**
   - `test_aqi_and_qa.py`: EPA AQI breakpoints, boundary classification, calibration slope/intercept math, QA flags (`VALID`, `SENSOR_FAULT`, `OUTLIER_SPIKE`, `HUMIDITY_INTERFERENCE`, `CALIBRATION_DRIFT`).
   - `test_hotspot.py`: Haversine spatial distance and multi-station hotspot clustering.
   - `test_auth.py`: Login failure (`401`), registration (`201`), duplicate registration (`409`), JWT `/auth/me`.
   - `test_stations_calibration.py`: Auth guards, spatial proximity filter, calibration recording & history.
   - `test_telemetry_alerts.py`: Single/batch telemetry ingestion, unknown station `404`, threshold alert triggering, acknowledge/resolve lifecycle, RBAC (`403` for non-admin rule creation).
   - `test_public_and_metrics.py`: Public vs operator station filtering, hotspot output, hourly trends, Prometheus `/metrics`.
   - Command: `cd backend && .venv/bin/pytest --cov=app --cov-report=term-missing`

2. **Frontend Component Tests (`frontend/src/tests/`)**
   - `AqiSummaryBar.test.tsx`, `HotspotMap.test.tsx`, `AlertsPanel.test.tsx` via Vitest + Testing Library.
   - Command: `cd frontend && npm test`

3. **End-to-End Browser Verification (`frontend/e2e/airsense.spec.ts`)**
   - Playwright test exercising live backend + frontend: dashboard load, operator login, live telemetry submission, AQI recomputation, and public portal toggle.
   - Command: `cd frontend && npx playwright test`

## Known Limitations
- In-memory SQLite tests validate API/ORM logic; TimescaleDB hypertable compression & continuous aggregates are verified against the `timescale/timescaledb-ha:pg16` container.
