from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass
from typing import Iterable


FEATURE_NAMES = ("altitude", "airspeed", "vertical_speed", "engine_1", "engine_2", "pitch", "roll", "yaw_rate")


@dataclass(frozen=True)
class Telemetry:
    timestamp: float
    altitude: float
    airspeed: float
    vertical_speed: float
    engine_1: float
    engine_2: float
    pitch: float
    roll: float
    yaw_rate: float


class TelemetrySimulator:
    """Deterministic synthetic flight telemetry with bounded physical values."""

    def __init__(self, seed: int = 7):
        self.random = random.Random(seed)
        self.timestamp = 0.0
        self.altitude = 11500.0
        self.airspeed = 455.0
        self.vertical_speed = 0.0
        self.engine_1 = 82.0
        self.engine_2 = 81.0
        self.pitch = 1.4
        self.roll = 0.3
        self.yaw_rate = 0.0

    def reset(self) -> None:
        state = TelemetrySimulator()
        self.__dict__.update(state.__dict__)

    def inject_anomaly(self) -> None:
        self.engine_2 -= self.random.uniform(18, 28)
        self.vertical_speed += self.random.uniform(9, 16)
        self.roll += self.random.uniform(14, 22)

    def sample(self) -> Telemetry:
        self.timestamp += 1
        self.altitude = min(43000, max(500, self.altitude + self.vertical_speed * .25 + self.random.uniform(-12, 12)))
        self.airspeed = min(560, max(180, self.airspeed + self.random.uniform(-4, 4)))
        self.vertical_speed = max(-3200, min(3200, self.vertical_speed + self.random.uniform(-55, 55)))
        self.engine_1 = max(8, min(108, self.engine_1 + self.random.uniform(-1.6, 1.6)))
        if self.engine_2 < 65:
            self.engine_2 = max(0, self.engine_2 - self.random.uniform(-.5, 2.5))
            self.roll += self.random.uniform(1, 6)
        else:
            self.engine_2 = max(8, min(108, self.engine_2 + self.random.uniform(-1.6, 1.6)))
        self.pitch = max(-16, min(18, self.pitch + self.vertical_speed / 900 + self.random.uniform(-.35, .35)))
        self.roll = max(-42, min(42, self.roll * .94 + self.random.uniform(-2.2, 2.2)))
        self.yaw_rate = max(-6, min(6, self.yaw_rate * .88 + self.roll / 24 + self.random.uniform(-.22, .22)))
        return Telemetry(round(self.timestamp, 3), *(round(getattr(self, name), 2) for name in FEATURE_NAMES))
