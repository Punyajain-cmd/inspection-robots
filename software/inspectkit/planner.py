"""Choose a machine for an asset and lay out the mission."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

from . import physics
from .fleet import FLEET, Robot

SUPPORT_NAMES = {
    "FS-01": "Culvert portal ramp",
    "FS-02": "Operator console",
    "FS-03": "Manhole davit and tripod",
    "FS-04": "Wash-down tray",
    "FS-05": "External hydraulic power pack",
    "FS-06": "Recovery winch",
}


@dataclass
class Asset:
    asset_id: str
    kind: str
    access_mm: float
    length_m: float
    water: str = "dry"
    defects: tuple[str, ...] = ()
    hazardous: bool = False
    bends: int = 0
    metal: bool = False
    current_mps: float = 0.0


@dataclass
class Candidate:
    robot: Robot
    score: float
    reasons: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.blockers


def evaluate(robot: Robot, asset: Asset) -> Candidate:
    c = Candidate(robot, 0.0)
    if asset.kind not in robot.assets:
        c.blockers.append(f"not designed for {asset.kind}")
        return c
    c.score += 50 if robot.assets[0] == asset.kind else 35
    c.reasons.append(f"designed for {asset.kind}")
    if asset.access_mm < robot.min_access_mm:
        c.blockers.append(f"needs {robot.min_access_mm} mm access")
    if asset.access_mm > robot.max_access_mm:
        c.blockers.append(f"works up to {robot.max_access_mm} mm")
    if asset.water not in robot.water:
        c.blockers.append(f"not for {asset.water} conditions")
    if asset.hazardous and not robot.hazardous:
        c.blockers.append("no hazardous-area powertrain")
    if robot.locomotion == "swimming" and asset.current_mps > 0.3:
        c.blockers.append("current above 0.3 m/s")
    if asset.length_m > robot.range_m:
        c.score -= 15
        c.reasons.append(f"range {robot.range_m:g} m, needs more than one access")
    else:
        c.score += 10
    if asset.defects:
        covered = [d for d in asset.defects if d in robot.defects]
        if not covered:
            c.blockers.append("no sensor for the requested defects")
        c.score += 30 * len(covered) / len(asset.defects)
        if covered:
            c.reasons.append("covers " + ", ".join(covered))
    return c


def rank(asset: Asset) -> list[Candidate]:
    found = [evaluate(r, asset) for r in FLEET if asset.kind in r.assets]
    return sorted(found, key=lambda c: (not c.ok, -c.score))


def link_choice(asset: Asset, robot: Robot) -> str:
    if robot.power in ("tether", "hydraulic"):
        return "fiber or copper in the tether"
    if asset.metal and asset.water == "dry":
        fc = physics.te11_cutoff(asset.access_mm / 1000.0)
        if fc < 900e6:
            return f"UHF radio, pipe waveguide cutoff {fc / 1e6:.0f} MHz"
    if asset.water == "flooded":
        return "acoustic telemetry, imagery on retrieval"
    return "radio line of sight, store on board"


def checklist(asset: Asset, robot: Robot) -> list[str]:
    steps = [
        "Confirm the permit and isolate the asset.",
        "Test the atmosphere at the access point.",
        "Check sensor calibration dates.",
        "Zero the payout encoder at the access datum.",
        "Confirm the retrieval line and the recovery plan.",
    ]
    if robot.locomotion == "magnetic":
        steps.append("Check magnet hold on a sample of the surface.")
    if robot.locomotion == "swimming":
        steps.append("Trim buoyancy and check the current.")
    if robot.locomotion == "flying":
        steps.append("Check rotors, cage, and battery.")
    if robot.power == "hydraulic":
        steps.append("Place the power pack outside the classified zone.")
    if asset.water != "dry":
        steps.append("Check seals and glands.")
    steps.append("Run the survey and log records with uncertainty.")
    steps.append("Retrieve, clean, and inspect the robot.")
    return steps


def plan(asset: Asset) -> dict:
    ranked = rank(asset)
    usable = [c for c in ranked if c.ok]
    if not usable:
        return {
            "asset_id": asset.asset_id,
            "robot": None,
            "rejected": [{"robot": c.robot.name, "blockers": c.blockers} for c in ranked],
        }
    best = usable[0]
    robot = best.robot
    legs = max(1, -(-int(asset.length_m) // int(robot.range_m)))
    travel_s = 2.0 * asset.length_m / robot.speed_mps
    setup_s = 1800.0 * legs
    tether = physics.tether_tension(5.0, 0.2, asset.bends) if robot.power == "tether" else 0.0
    return {
        "asset_id": asset.asset_id,
        "robot": robot.name,
        "sheet": robot.sheet,
        "score": round(best.score, 1),
        "reasons": best.reasons,
        "legs": legs,
        "duration_h": round((travel_s + setup_s) / 3600.0, 2),
        "tether_tension_n": round(tether, 1),
        "link": link_choice(asset, robot),
        "support": [f"{s} {SUPPORT_NAMES[s]}" for s in robot.support],
        "checklist": checklist(asset, robot),
        "alternatives": [c.robot.name for c in usable[1:]],
        "rejected": [{"robot": c.robot.name, "blockers": c.blockers} for c in ranked if not c.ok],
    }


def asset_dict(asset: Asset) -> dict:
    return asdict(asset)
