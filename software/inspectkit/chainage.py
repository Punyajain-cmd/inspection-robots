"""Chainage: a particle filter on arc length s with a slip bias."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass
class Estimate:
    s: float
    sigma: float
    slip: float

    def __str__(self) -> str:
        return f"s = {self.s:.2f} m +/- {self.sigma:.2f} m"


class ChainageFilter:
    """Particles carry (s, slip). slip is the fraction of wheel travel lost."""

    def __init__(
        self,
        particles: int = 400,
        s0: float = 0.0,
        s0_sigma: float = 0.05,
        slip0: float = 0.05,
        slip_sigma: float = 0.08,
        seed: int = 1,
    ):
        if particles < 10:
            raise ValueError("use at least 10 particles")
        self.rng = random.Random(seed)
        self.n = particles
        self.s = [self.rng.gauss(s0, s0_sigma) for _ in range(particles)]
        self.slip = [self._clip(self.rng.gauss(slip0, slip_sigma)) for _ in range(particles)]
        self.w = [1.0 / particles] * particles

    @staticmethod
    def _clip(slip: float) -> float:
        return min(max(slip, -0.2), 0.8)

    def predict(self, wheel_travel: float, noise: float = 0.02, slip_walk: float = 0.01) -> None:
        for i in range(self.n):
            self.slip[i] = self._clip(self.slip[i] + self.rng.gauss(0.0, slip_walk))
            step = wheel_travel * (1.0 - self.slip[i])
            self.s[i] += step + self.rng.gauss(0.0, noise * abs(wheel_travel) + 1e-4)

    def update(self, measured: float, sigma: float) -> None:
        if sigma <= 0:
            raise ValueError("sigma must be positive")
        logs = [math.log(w + 1e-300) - 0.5 * ((s - measured) / sigma) ** 2 for s, w in zip(self.s, self.w)]
        peak = max(logs)
        weights = [math.exp(v - peak) for v in logs]
        total = sum(weights)
        self.w = [w / total for w in weights]
        if self.effective_sample_size() < self.n / 2:
            self.resample()

    def update_payout(self, payout: float, sigma: float = 0.1) -> None:
        self.update(payout, sigma)

    def update_acoustic(self, distance: float, sigma: float = 0.3, origin: float = 0.0) -> None:
        self.update(origin + distance, sigma)

    def update_sonde(self, fix: float, sigma: float = 0.5) -> None:
        self.update(fix, sigma)

    def update_event(self, features: list[float], sigma: float = 0.05, gate: float = 3.0) -> float | None:
        """Snap toward the nearest known structural feature if it is close enough."""
        if not features:
            return None
        est = self.estimate()
        nearest = min(features, key=lambda f: abs(f - est.s))
        if abs(nearest - est.s) > max(gate * est.sigma, 0.5):
            return None
        self.update(nearest, sigma)
        return nearest

    def effective_sample_size(self) -> float:
        return 1.0 / sum(w * w for w in self.w)

    def resample(self) -> None:
        step = 1.0 / self.n
        start = self.rng.random() * step
        cumulative = self.w[0]
        j = 0
        new_s, new_slip = [], []
        for i in range(self.n):
            u = start + i * step
            while u > cumulative and j < self.n - 1:
                j += 1
                cumulative += self.w[j]
            new_s.append(self.s[j])
            new_slip.append(self.slip[j])
        self.s, self.slip = new_s, new_slip
        self.w = [step] * self.n

    def estimate(self) -> Estimate:
        mean = sum(s * w for s, w in zip(self.s, self.w))
        var = sum(w * (s - mean) ** 2 for s, w in zip(self.s, self.w))
        slip = sum(k * w for k, w in zip(self.slip, self.w))
        return Estimate(mean, math.sqrt(var), slip)


def smooth_track(observations: list[tuple[float, float]], moves: list[float], move_sigma: float = 0.05) -> list[float]:
    """Batch least-squares smoothing of a 1D track.

    observations[i] = (measured s, sigma); use sigma=inf where there is no fix.
    moves[i] is the travel from i to i+1. Solves the tridiagonal normal equations.
    """
    n = len(observations)
    if n == 0:
        return []
    if len(moves) != n - 1:
        raise ValueError("need one move between each pair of observations")
    k = 1.0 / move_sigma**2
    diag = [0.0] * n
    off = [-k] * (n - 1)
    rhs = [0.0] * n
    for i, (z, sigma) in enumerate(observations):
        if math.isfinite(sigma):
            info = 1.0 / sigma**2
            diag[i] += info
            rhs[i] += info * z
    for i, d in enumerate(moves):
        diag[i] += k
        diag[i + 1] += k
        rhs[i] -= k * d
        rhs[i + 1] += k * d
    if all(not math.isfinite(s) for _, s in observations):
        raise ValueError("at least one absolute fix is needed")
    c = [0.0] * n
    d = [0.0] * n
    c[0] = off[0] / diag[0] if n > 1 else 0.0
    d[0] = rhs[0] / diag[0]
    for i in range(1, n):
        denom = diag[i] - off[i - 1] * c[i - 1]
        c[i] = off[i] / denom if i < n - 1 else 0.0
        d[i] = (rhs[i] - off[i - 1] * d[i - 1]) / denom
    x = [0.0] * n
    x[-1] = d[-1]
    for i in range(n - 2, -1, -1):
        x[i] = d[i] - c[i] * x[i + 1]
    return x
