"""Check made robot bodies against the shop capacities of MF-01 to MF-04."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))
sys.path.insert(0, str(ROOT / "papers"))

from build_route import is_bought  # noqa: E402
from expansion import BUILDERS as EXPANSION_BUILDERS  # noqa: E402
from robots import BUILDERS as ROBOT_BUILDERS  # noqa: E402

FURNACE = (700.0, 460.0, 240.0)
SAW_BLANK = (680.0, 420.0)
SAW_BAR = 40.0
LATHE_SWING = 460.0
LATHE_CENTRES = 560.0
QUENCH = (680.0, 440.0)


def bbox(shape):
    val = shape.val() if hasattr(shape, "val") else shape
    bb = val.BoundingBox()
    return sorted((bb.xlen, bb.ylen, bb.zlen), reverse=True)


def fits(dims, chamber):
    return all(a <= b + 1e-6 for a, b in zip(sorted(dims, reverse=True), sorted(chamber, reverse=True)))


def turned_diameter(dims):
    long, mid, short = dims
    if abs(mid - short) <= 0.15 * max(mid, short):
        return mid
    if abs(long - mid) <= 0.15 * max(long, mid) and short < 0.5 * long:
        return long
    return None


def main() -> int:
    fails, made = [], 0
    for stem, builder in [*ROBOT_BUILDERS, *EXPANSION_BUILDERS]:
        for _name, shape, _color, desc in builder().parts:
            if is_bought(desc):
                continue
            made += 1
            dims = bbox(shape)
            checks = [
                ("furnace", fits(dims, FURNACE)),
                ("saw blank", fits(dims[:2], SAW_BLANK) or dims[1] <= SAW_BAR),
                ("quench basket", fits(dims[:2], QUENCH) or dims[0] <= 200),
            ]
            diameter = turned_diameter(dims)
            if diameter is not None:
                checks.append(("lathe swing", diameter <= LATHE_SWING))
                checks.append(("lathe centres", dims[0] <= LATHE_CENTRES or dims[1] > SAW_BAR))
            fails += [(stem, desc, name, dims) for name, ok in checks if not ok]
    print(f"made robot bodies {made}, capacity fails {len(fails)}")
    for stem, desc, name, dims in fails:
        print(stem, desc, name, " ".join(f"{v:.1f}" for v in dims))
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
