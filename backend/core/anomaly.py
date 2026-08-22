from __future__ import annotations

from dataclasses import dataclass
from dataclasses import asdict
import math

from .telemetry import FEATURE_NAMES, Telemetry


BASELINE = {"altitude": (8000, 40000), "airspeed": (220, 520), "vertical_speed": (-1800, 1800),
            "engine_1": (48, 98), "engine_2": (48, 98), "pitch": (-8, 10), "roll": (-18, 18), "yaw_rate": (-1.8, 1.8)}


@dataclass(frozen=True)
class Analysis:
    anomaly_score: float
    is_anomaly: bool
    severity: str
    reasons: tuple[str, ...]


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def validate_telemetry(payload: dict) -> Telemetry:
    if not isinstance(payload, dict):
        raise TypeError("telemetry must be an object")
    missing = [name for name in ("timestamp", *FEATURE_NAMES) if name not in payload]
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))
    values = {}
    for name in ("timestamp", *FEATURE_NAMES):
        try:
            number = float(payload[name])
        except (TypeError, ValueError) as error:
            raise ValueError(f"{name} must be numeric") from error
        if not math.isfinite(number):
            raise ValueError(f"{name} must be finite")
        values[name] = number
    limits = ((500, 43000), (100, 650), (-3500, 3500), (0, 120), (0, 120), (-30, 30), (-60, 60), (-12, 12))
    for name, (lower, upper) in zip(FEATURE_NAMES, limits):
        if not lower <= values[name] <= upper:
            raise ValueError(f"{name} outside physical range {lower} to {upper}")
    return Telemetry(**values)


def analyze(telemetry: Telemetry) -> Analysis:
    scores, reasons = [], []
    for name in FEATURE_NAMES:
        low, high = BASELINE[name]
        center, spread = (low + high) / 2, (high - low) / 2
        deviation = abs(getattr(telemetry, name) - center) / spread
        scores.append(max(0, deviation - 1))
        if deviation > 1:
            direction = "low" if getattr(telemetry, name) < center else "high"
            reasons.append(f"{name.replace('_', ' ').title()} {direction}")
    raw_score = math.tanh(sum(scores) / 2)
    severity = "normal" if raw_score < .34 else "caution" if raw_score < .67 else "critical"
    return Analysis(round(raw_score, 3), raw_score >= .34, severity, tuple(reasons[:4]))


def analyze_payload(payload: dict) -> dict:
    telemetry = validate_telemetry(payload)
    analysis = analyze(telemetry)
    return {"ok": True, "telemetry": asdict(telemetry), "analysis": asdict(analysis),
            "safety_gate": safety_gate(telemetry, analysis)}


def safety_gate(telemetry: Telemetry, analysis: Analysis) -> dict:
    actions = []
    if telemetry.engine_2 < telemetry.engine_1 * .70 or telemetry.engine_2 < 40: actions.append("DECLARE_ENGINE_ASYMMETRY")
    if abs(telemetry.roll) > 25 or abs(telemetry.yaw_rate) > 3: actions.append("STABILIZE_ATTITUDE")
    if telemetry.altitude < 2500 and telemetry.vertical_speed < -900: actions.append("EXECUTE_RECOVERY_CHECKLIST")
    if analysis.severity == "critical" and not actions: actions.append("INSPECT_AT_NEXT_STATION")
    if not actions: actions.append("CONTINUE_MONITORING")
    return {"decision": "ALERT" if len(actions) > 1 or actions[0] != "CONTINUE_MONITORING" else "MONITOR",
            "actions": tuple(actions), "confidence": round(min(.99, .62 + analysis.anomaly_score * .38), 3)}


def summarize(records: Iterable[Telemetry]) -> dict:
    records = list(records)
    if not records: return {"count": 0, "anomalies": 0, "peak_score": 0}
    analyses = [analyze(record) for record in records]
    return {"count": len(records), "anomalies": sum(item.is_anomaly for item in analyses),
            "peak_score": max(item.anomaly_score for item in analyses)}
