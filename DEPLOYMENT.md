# AirSense — Deployment & Operations

## Container Architecture
- `db`: `timescale/timescaledb-ha:pg16` initialized with `infra/db/init.sql` (hypertable + PostGIS GIST index + continuous aggregate).
- `mosquitto`: Eclipse Mosquitto MQTT broker on port `1881` -> `1883`.
- `kafka`: Redpanda single-node Kafka-compatible broker on port `9101`.
- `api`: Multi-stage Python 3.12 non-root container (`backend/Dockerfile`) exposing port `8101` with `/api/v1/health` healthcheck.
- `web`: Multi-stage Node 22 build served via Nginx (`frontend/Dockerfile`) on port `3101` with `/api/` reverse proxy.
- `prometheus` & `grafana`: Provisioned scraping and prebuilt `AirSense Pollution Intelligence` dashboard.

## Production Checklist
1. Set a unique 32+ character `SECRET_KEY` and strong database/Grafana credentials.
2. Set `AUTO_SEED_DEMO=false` in production and manage users via admin onboarding.
3. Run `alembic upgrade head` when applying schema revisions.
4. Terminate TLS at an upstream ingress/load balancer and restrict CORS to production origins.

## Backup & Recovery
- Snapshot the `airsense_pgdata` volume with `pg_dump` or TimescaleDB-compatible filesystem snapshots.
