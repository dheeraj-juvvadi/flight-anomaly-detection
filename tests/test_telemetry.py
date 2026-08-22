import pytest

from backend.core.anomaly import analyze_payload, validate_telemetry
from backend.core.telemetry import TelemetrySimulator


VALID = {"timestamp": 1, "altitude": 11500, "airspeed": 450, "vertical_speed": 20,
         "engine_1": 84, "engine_2": 83, "pitch": 2, "roll": 1, "yaw_rate": 0}


def test_simulator_is_deterministic_and_bounded():
    left = [TelemetrySimulator(11).sample().__dict__ for _ in range(80)]
    right = [TelemetrySimulator(11).sample().__dict__ for _ in range(80)]
    assert left == right
    assert all(500 <= record["altitude"] <= 43000 for record in left)


def test_normal_payload_is_monitored():
    result = analyze_payload(VALID)
    assert result["ok"] is True
    assert result["analysis"]["severity"] == "normal"
    assert result["safety_gate"]["actions"] == ("CONTINUE_MONITORING",)


@pytest.mark.parametrize("field,value", [
    ("altitude", 100000), ("airspeed", "fast"), ("vertical_speed", float("nan")),
    ("engine_2", None), ("pitch", -99), ("roll", 999),
])
def test_rejects_invalid_fields(field, value):
    payload = {**VALID, field: value}
    with pytest.raises(ValueError):
        analyze_payload(payload)


def test_missing_fields_are_reported():
    with pytest.raises(ValueError, match="missing fields"):
        analyze_payload({key: value for key, value in VALID.items() if key != "roll"})
