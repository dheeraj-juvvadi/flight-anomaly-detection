"""Compatibility facade used by the API and evaluation scripts."""

from .telemetry import Telemetry, TelemetrySimulator

__all__ = ["Telemetry", "TelemetrySimulator"]
