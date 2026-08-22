import json
from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_python_handlers_are_declared_explicitly():
    config = json.loads((ROOT / "vercel.json").read_text())
    handlers = {f"api/{name}.py" for name in ("health", "telemetry")}
    assert set(config["functions"]) == handlers
    assert all(path.is_file() for path in (ROOT / handler for handler in handlers))
