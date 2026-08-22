"""Static interface plus API bridge for local product QA."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "backend"))
from core.telemetry import TelemetrySimulator

simulators = {}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            return self._json({"ok": True})
        if parsed.path != "/api/telemetry":
            return super().do_GET()
        stream = parse_qs(parsed.query).get("stream", ["default"])[0][:64]
        simulator = simulators.setdefault(stream, TelemetrySimulator(seed=sum(map(ord, stream)) % 251))
        sample = simulator.sample()
        from core.anomaly import analyze
        from dataclasses import asdict
        analysis = analyze(sample)
        self._json({"ok": True, **asdict(sample), "analysis": asdict(analysis)})

    def _json(self, payload):
        encoded = json.dumps(payload, separators=(",", ":")).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 3000), Handler).serve_forever()
