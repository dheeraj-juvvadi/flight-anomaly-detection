# Aeronet Flight Anomaly Room

A deterministic flight-telemetry monitoring product with an aviation control-room interface. The application generates bounded synthetic telemetry, computes a transparent composite anomaly score, applies a rule-based safety gate, and exposes the full stream through a Vercel-compatible JSON function.

## Product Features

- Continuous altitude, airspeed, vertical speed, twin-engine, pitch, roll, and yaw-rate visualization.
- Composite anomaly gauge with normal, caution, and critical states.
- Safety-gate actions for engine asymmetry, attitude instability, recovery checks, inspection, and continued monitoring.
- Operator-triggered anomaly injection for demonstrations and failure-path rehearsal.
- Pause, reset, JSON export, Escape-to-pause, visible keyboard focus, reduced-motion support, and minimum-height controls.
- Explicit API, network, and malformed-response errors instead of silently freezing the dashboard.

## Architecture

```
Deterministic simulator (seeded random walk + physical bounds)
        |
GET /api/telemetry?stream=<id>
        |
Range validation -> feature deviations -> tanh composite score
        |
Severity classification -> safety gate -> browser trace
```

The Python core is intentionally deterministic and dependency-free. `backend/core/telemetry.py` produces reproducible samples. `backend/core/anomaly.py` validates physical limits and explains every alert. `api/telemetry.py` adapts the same core to serverless deployment.

## API Contract

```text
GET /api/telemetry?stream=flight-001
POST /api/telemetry?stream=flight-001
```

A successful response contains numeric telemetry fields plus:

```json
{
  "ok": true,
  "analysis": {"anomaly_score": 0.82,"is_anomaly": true,"severity": "critical","reasons": ["Engine 2 low"]},
  "safety_gate": {"decision": "ALERT","actions": ["DECLARE_ENGINE_ASYMMETRY"],"confidence": 0.93}
}
```

The client treats non-2xx responses or `"ok": false` as degraded states and pauses rather than displaying invalid data.

## Validation

From the repository root:

```bash
PYTHONPATH=.:.runtime python3 -m pytest -q tests
npm test
npm start
```

The test suite covers seeded determinism, physical bounds, missing fields, non-finite values, out-of-range values, normal-state safety decisions, complete analysis payloads, explicit function configuration, and the UI control contract.

## Production Deployment

Vercel hosts `index.html`, static assets, and both explicitly declared `/api/*.py` functions because the runtime path uses only the Python standard library. The repository retains Dockerfiles for containerized backend workflows. Production integration with trained NASA DASHlink models would require model storage, preprocessing, persistent telemetry transport, CORS policy, and authentication. The linked project is named `flight-anomaly-detection`.

After the deployment quota resets, build and deploy with one command from this repository root:

```bash
vercel build --yes && vercel deploy --prebuilt --prod --yes
```

Smoke-check `GET /`, `GET /api/health`, and `GET /api/telemetry?stream=production-smoke`. The dashboard must stream without console or asset failures, pause on Escape, resume from keyboard activation, and preserve valid telemetry bounds.
