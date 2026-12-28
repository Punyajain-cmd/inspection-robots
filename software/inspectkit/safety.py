"""Rule-based safety monitor for a survey in progress.

Thresholds are design defaults for this study. A site procedure overrides them.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Limits:
    o2_min: float = 19.5
    o2_max: float = 23.5
    lel_max: float = 10.0
    h2s_max: float = 10.0
    co_max: float = 25.0
    tension_max: float = 200.0
    battery_min: float = 20.0
    uncertainty_max: float = 1.0
    link_timeout_s: float = 5.0


@dataclass
class Telemetry:
    o2: float = 20.9
    lel: float = 0.0
    h2s: float = 0.0
    co: float = 0.0
    tension: float = 0.0
    battery: float = 100.0
    uncertainty: float = 0.1
    link_age_s: float = 0.0
    leak: bool = False


@dataclass
class Decision:
    action: str
    reasons: list[str] = field(default_factory=list)


ORDER = {"continue": 0, "hold": 1, "return": 2, "stop": 3}


def assess(t: Telemetry, limits: Limits | None = None, hazardous_rated: bool = False) -> Decision:
    lim = limits or Limits()
    action = "continue"
    reasons: list[str] = []

    def raise_to(level: str, why: str) -> None:
        nonlocal action
        reasons.append(why)
        if ORDER[level] > ORDER[action]:
            action = level

    if t.leak:
        raise_to("return", "water inside the hull")
    if t.link_age_s > lim.link_timeout_s:
        raise_to("stop", "link lost")
    if t.tension > lim.tension_max:
        raise_to("stop", "tether tension above limit")
    if t.lel > lim.lel_max and not hazardous_rated:
        raise_to("stop", "flammable gas above limit")
    if not lim.o2_min <= t.o2 <= lim.o2_max:
        raise_to("hold", "oxygen out of range at the entry")
    if t.h2s > lim.h2s_max or t.co > lim.co_max:
        raise_to("hold", "toxic gas above limit at the entry")
    if t.battery < lim.battery_min:
        raise_to("return", "battery low")
    if t.uncertainty > lim.uncertainty_max:
        raise_to("hold", "position uncertainty too large")
    return Decision(action, reasons)
