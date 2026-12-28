"""Synthetic survey. Output is labelled simulated everywhere it is written."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from .chainage import ChainageFilter, smooth_track
from .fleet import get
from .records import Calibration, Record, Survey, severity_from_crack


@dataclass
class SimResult:
    truth: list[float]
    odometry: list[float]
    estimate: list[float]
    sigma: list[float]
    smoothed: list[float]
    survey: Survey

    def metrics(self) -> dict:
        def rmse(xs):
            return math.sqrt(sum((a - b) ** 2 for a, b in zip(xs, self.truth)) / len(xs))

        inside = sum(abs(e - t) <= 2 * max(s, 1e-6) for e, t, s in zip(self.estimate, self.truth, self.sigma))
        return {
            "odometry_rmse_m": round(rmse(self.odometry), 3),
            "filter_rmse_m": round(rmse(self.estimate), 3),
            "smoothed_rmse_m": round(rmse(self.smoothed), 3),
            "within_2_sigma": round(inside / len(self.truth), 3),
            "simulated": True,
        }


def run_survey(
    robot: str = "Section",
    length_m: float = 60.0,
    step_m: float = 0.5,
    slip: float = 0.12,
    joint_spacing: float = 6.0,
    payout_every: int = 4,
    defects: int = 6,
    particles: int = 400,
    seed: int = 7,
) -> SimResult:
    rng = random.Random(seed)
    machine = get(robot)
    joints = [joint_spacing * i for i in range(1, int(length_m / joint_spacing) + 1)]
    defect_at = sorted(rng.uniform(2.0, length_m - 1.0) for _ in range(defects))
    filt = ChainageFilter(particles=particles, seed=seed)
    start = datetime(2026, 12, 28, 9, 0, tzinfo=timezone.utc)
    cal = Calibration("CAM-SIM-01", "2026-12-01", 365, "simulated reference target")
    survey = Survey(f"SIM-{seed:04d}", "SIM-ASSET-001", machine.name, length_m)

    truth, odo, est, sig, obs, moves = [0.0], [0.0], [0.0], [0.05], [(0.0, 0.05)], []
    s = 0.0
    wheel = 0.0
    i = 0
    pending = list(defect_at)
    while s < length_m - 1e-9:
        i += 1
        advance = min(step_m, length_m - s)
        prev = s
        s += advance
        local_slip = min(max(slip + 0.05 * math.sin(s / 7.0) + rng.gauss(0, 0.02), 0.0), 0.6)
        travel = advance / (1.0 - local_slip)
        wheel += travel
        filt.predict(travel)
        fix = (0.0, math.inf)
        if payout_every and i % payout_every == 0:
            z = s + rng.gauss(0, 0.1)
            filt.update_payout(z, 0.1)
            fix = (z, 0.1)
        crossed = [j for j in joints if prev < j <= s]
        if crossed:
            # The event is seen at the joint; carry it forward to the current step.
            offset = s - crossed[-1]
            e = filt.estimate()
            nearest = min(joints, key=lambda j: abs(j - (e.s - offset)))
            if abs(nearest - (e.s - offset)) <= max(3 * e.sigma, 0.5):
                z = nearest + offset
                filt.update(z, 0.05)
                fix = (z, 0.05)
        e = filt.estimate()
        truth.append(s)
        odo.append(wheel)
        est.append(e.s)
        sig.append(e.sigma)
        obs.append(fix)
        moves.append(travel * (1.0 - e.slip))
        while pending and pending[0] <= s:
            pending.pop(0)
            width = round(rng.uniform(0.05, 4.0), 2)
            survey.add(
                Record(
                    asset_id=survey.asset_id,
                    chainage_m=round(min(max(e.s, 0.0), length_m), 3),
                    uncertainty_m=round(max(e.sigma, 0.01), 3),
                    timestamp=(start + timedelta(seconds=s / machine.speed_mps)).isoformat(),
                    sensor="camera",
                    value=width,
                    unit="mm",
                    calibration=cal,
                    code="CRK",
                    severity=severity_from_crack(width),
                    clock=round(rng.uniform(0, 12), 1),
                    simulated=True,
                ),
                strict=False,
            )
    smoothed = smooth_track(obs, moves, 0.05)
    return SimResult(truth, odo, est, sig, smoothed, survey)
