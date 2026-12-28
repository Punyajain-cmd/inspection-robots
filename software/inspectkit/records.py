"""Inspection records: asset, position, time, sensor value, calibration, uncertainty."""

from __future__ import annotations

import csv
import io
import json
import math
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

DEFECT_CODES = {
    "CRK": "Crack",
    "COR": "Corrosion or wall loss",
    "SED": "Sediment or deposit",
    "DEF": "Deformation or ovality",
    "JNT": "Joint defect",
    "LEK": "Leak or infiltration",
    "WLD": "Weld indication",
    "DEL": "Delamination or disbond",
    "GAS": "Atmosphere reading",
    "OBS": "Obstruction",
    "REF": "Reference or calibration reading",
}


@dataclass
class Calibration:
    sensor_id: str
    calibrated_on: str
    valid_days: int = 365
    reference: str = ""

    def expired(self, at: datetime) -> bool:
        start = datetime.fromisoformat(self.calibrated_on)
        if start.tzinfo is None:
            start = start.replace(tzinfo=timezone.utc)
        return (at - start).days > self.valid_days


@dataclass
class Record:
    asset_id: str
    chainage_m: float
    uncertainty_m: float
    timestamp: str
    sensor: str
    value: float
    unit: str
    calibration: Calibration
    code: str = "REF"
    severity: int = 1
    clock: float | None = None
    note: str = ""
    simulated: bool = False

    def problems(self, max_uncertainty: float = 0.5) -> list[str]:
        out = []
        if not self.asset_id.strip():
            out.append("missing asset id")
        if not math.isfinite(self.chainage_m) or self.chainage_m < 0:
            out.append("chainage must be a non-negative number")
        if not math.isfinite(self.uncertainty_m) or self.uncertainty_m <= 0:
            out.append("uncertainty must be published and positive")
        elif self.uncertainty_m > max_uncertainty:
            out.append(f"uncertainty above {max_uncertainty} m")
        if not math.isfinite(self.value):
            out.append("sensor value is not finite")
        if not self.unit:
            out.append("missing unit")
        if self.code not in DEFECT_CODES:
            out.append(f"unknown code {self.code}")
        if not 1 <= self.severity <= 5:
            out.append("severity must be 1 to 5")
        if self.clock is not None and not 0 <= self.clock <= 12:
            out.append("clock position must be 0 to 12")
        try:
            at = datetime.fromisoformat(self.timestamp)
            if at.tzinfo is None:
                out.append("timestamp needs a time zone")
            elif self.calibration.expired(at):
                out.append("calibration expired")
        except ValueError:
            out.append("bad timestamp or calibration date")
        if not self.calibration.sensor_id:
            out.append("missing calibration sensor id")
        return out

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Record":
        data = dict(data)
        data["calibration"] = Calibration(**data["calibration"])
        return cls(**data)


def severity_from_wall_loss(nominal: float, measured: float) -> int:
    """Grade wall loss 1 (minor) to 5 (severe). A design heuristic, not a code."""
    if nominal <= 0:
        raise ValueError("nominal thickness must be positive")
    loss = max(0.0, 1.0 - measured / nominal)
    for grade, limit in ((1, 0.05), (2, 0.10), (3, 0.20), (4, 0.35)):
        if loss < limit:
            return grade
    return 5


def severity_from_crack(width_mm: float) -> int:
    for grade, limit in ((1, 0.1), (2, 0.3), (3, 1.0), (4, 3.0)):
        if width_mm < limit:
            return grade
    return 5


@dataclass
class Survey:
    survey_id: str
    asset_id: str
    robot: str
    length_m: float
    records: list[Record] = field(default_factory=list)

    def add(self, record: Record, strict: bool = True) -> list[str]:
        problems = record.problems()
        if record.asset_id != self.asset_id:
            problems.append("record belongs to another asset")
        if record.chainage_m > self.length_m:
            problems.append("chainage beyond asset length")
        if problems and strict:
            raise ValueError("; ".join(problems))
        self.records.append(record)
        return problems

    def defects(self, min_severity: int = 3) -> list[Record]:
        return sorted(
            (r for r in self.records if r.code != "REF" and r.severity >= min_severity),
            key=lambda r: r.chainage_m,
        )

    def condition_index(self) -> float:
        """Weighted defect score per 100 m. Lower is better."""
        score = sum(r.severity**2 for r in self.records if r.code not in ("REF", "GAS"))
        return score * 100.0 / self.length_m if self.length_m > 0 else 0.0

    def summary(self) -> dict:
        counts: dict[str, int] = {}
        for r in self.records:
            counts[r.code] = counts.get(r.code, 0) + 1
        return {
            "survey_id": self.survey_id,
            "asset_id": self.asset_id,
            "robot": self.robot,
            "records": len(self.records),
            "by_code": counts,
            "worst_severity": max((r.severity for r in self.records), default=0),
            "condition_index": round(self.condition_index(), 2),
            "simulated": any(r.simulated for r in self.records),
        }

    def to_json(self) -> str:
        return json.dumps(
            {
                "survey_id": self.survey_id,
                "asset_id": self.asset_id,
                "robot": self.robot,
                "length_m": self.length_m,
                "records": [r.to_dict() for r in self.records],
            },
            indent=2,
        )

    @classmethod
    def from_json(cls, text: str) -> "Survey":
        data = json.loads(text)
        survey = cls(data["survey_id"], data["asset_id"], data["robot"], data["length_m"])
        survey.records = [Record.from_dict(r) for r in data["records"]]
        return survey

    def to_csv(self) -> str:
        buf = io.StringIO()
        cols = ["asset_id", "chainage_m", "uncertainty_m", "timestamp", "sensor", "value", "unit", "code", "severity", "clock", "simulated"]
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerow(cols + ["calibration_id", "calibrated_on"])
        for r in self.records:
            row = [getattr(r, c) for c in cols]
            writer.writerow(row + [r.calibration.sensor_id, r.calibration.calibrated_on])
        return buf.getvalue()

    def to_geojson(self, centerline: list[tuple[float, float]]) -> dict:
        """Place records on a centerline given as (lon, lat) vertices."""
        features = []
        for r in self.records:
            lon, lat = point_along(centerline, r.chainage_m)
            features.append(
                {
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [lon, lat]},
                    "properties": {
                        "asset_id": r.asset_id,
                        "chainage_m": r.chainage_m,
                        "uncertainty_m": r.uncertainty_m,
                        "code": r.code,
                        "severity": r.severity,
                        "simulated": r.simulated,
                    },
                }
            )
        return {"type": "FeatureCollection", "features": features}

    def save(self, path: str | Path) -> None:
        Path(path).write_text(self.to_json(), encoding="utf-8")


def _distance(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat = math.radians((a[1] + b[1]) / 2)
    dx = math.radians(b[0] - a[0]) * 6_371_000 * math.cos(lat)
    dy = math.radians(b[1] - a[1]) * 6_371_000
    return math.hypot(dx, dy)


def point_along(centerline: list[tuple[float, float]], s: float) -> tuple[float, float]:
    if len(centerline) < 2:
        raise ValueError("centerline needs two or more points")
    remaining = s
    for a, b in zip(centerline, centerline[1:]):
        seg = _distance(a, b)
        if remaining <= seg and seg > 0:
            t = remaining / seg
            return a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        remaining -= seg
    return centerline[-1]


def compare_surveys(old: Survey, new: Survey, tolerance_m: float = 1.0) -> dict:
    """Match defects between two surveys of the same asset."""
    if old.asset_id != new.asset_id:
        raise ValueError("surveys are of different assets")
    before = old.defects(1)
    after = new.defects(1)
    used: set[int] = set()
    grown, stable, fresh = [], [], []
    for r in after:
        match = None
        for i, o in enumerate(before):
            if i in used or o.code != r.code:
                continue
            if abs(o.chainage_m - r.chainage_m) <= tolerance_m + o.uncertainty_m + r.uncertainty_m:
                match = i
                break
        if match is None:
            fresh.append(r)
            continue
        used.add(match)
        (grown if r.severity > before[match].severity else stable).append(r)
    missing = [o for i, o in enumerate(before) if i not in used]
    return {"new": fresh, "grown": grown, "stable": stable, "not_seen": missing}
