import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

from core.telemetry import TelemetrySimulator


simulators = {}


def app(environ, start_response):
    status_body_headers = handler(type("Request", (), {
        "method": environ.get("REQUEST_METHOD", "GET"),
        "scope": {"query_string": environ.get("QUERY_STRING", "").encode()},
    })())
    body, status, headers = status_body_headers
    start_response(f"{status} OK", list(headers.items()))
    return [body.encode()]


def handler(request):
    headers = {"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"}
    if request.method == "OPTIONS":
        return ("", 204, {**headers, "Access-Control-Allow-Headers": "Content-Type"})
    if request.method not in ("GET", "POST"):
        return (json.dumps({"ok": False, "error": "Method not allowed"}), 405, headers)
    try:
        query = dict(part.split("=", 1) for part in request.scope.get("query_string", b"").decode().split("&") if "=" in part)
        stream_id = str(query.get("stream", "default"))[:64]
        simulator = simulators.setdefault(stream_id, TelemetrySimulator(seed=sum(map(ord, stream_id)) % 251))
        sample = simulator.sample()
        from core.anomaly import analyze
        analysis = analyze(sample)
        from dataclasses import asdict
        body = {"ok": True, **asdict(sample), "analysis": asdict(analysis)}
        status = 200
    except Exception as error:
        body = {"ok": False, "error": str(error)}; status = 400
    return (json.dumps(body, separators=(",", ":")), status, headers)
