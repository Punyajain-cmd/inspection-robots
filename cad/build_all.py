"""Build every layout model, STEP, STL, PDF sheet, and DXF."""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path

import cadquery as cq

from draw import render_index, render_sheet
from expansion import BUILDERS as EXPANSION_BUILDERS
from machines import BUILDERS as MACHINE_BUILDERS
from robots import BUILDERS as ROBOT_BUILDERS
from support import BUILDERS as SUPPORT_BUILDERS

BUILDERS = ROBOT_BUILDERS + EXPANSION_BUILDERS + SUPPORT_BUILDERS + MACHINE_BUILDERS

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
STEP = OUT / "step"
STL = OUT / "stl"
PDF = OUT / "drawings"
DXF = OUT / "dxf"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", help="Filename stems to build, e.g. IR-18_elbow")
    args = parser.parse_args()
    for folder in (STEP, STL, PDF, DXF):
        folder.mkdir(parents=True, exist_ok=True)

    rows = []
    failures = []
    selected = BUILDERS
    if args.only:
        wanted = set(args.only)
        selected = [item for item in BUILDERS if item[0] in wanted]
        missing = wanted - {item[0] for item in selected}
        if missing:
            print("Unknown:", ", ".join(sorted(missing)))

    for stem, builder in selected:
        print(f"\n=== {stem} ===", flush=True)
        try:
            model = builder()
            compound = model.compound()
            bb = compound.BoundingBox()
            step_path = STEP / f"{stem}.step"
            stl_path = STL / f"{stem}.stl"
            pdf_path = PDF / f"{stem}.pdf"
            dxf_path = DXF / f"{stem}.dxf"
            model.assy.export(str(step_path))
            cq.exporters.export(compound, str(stl_path))
            meta = render_sheet(model, pdf_path, dxf_path, PDF / f"{stem}.png")
            row = {
                "file": stem,
                "number": model.number,
                "title": model.title,
                **meta,
                "xmin": round(bb.xmin, 1),
                "ymin": round(bb.ymin, 1),
                "zmin": round(bb.zmin, 1),
            }
            rows.append(row)
            print(
                f"  {meta['length']:.0f} x {meta['width']:.0f} x {meta['height']:.0f} mm"
                f"  sheet {meta['scale']}  zmin {bb.zmin:.1f}"
            )
        except Exception:
            failures.append(stem)
            traceback.print_exc()

    manifest_path = OUT / "manifest.json"
    merged = {row["file"]: row for row in rows}
    if args.only and manifest_path.exists():
        previous = json.loads(manifest_path.read_text(encoding="utf-8")).get("sheets", [])
        for row in previous:
            merged.setdefault(row["file"], row)
    ordered = [merged[stem] for stem, _ in BUILDERS if stem in merged]
    if len(ordered) == len(BUILDERS):
        render_index(ordered, PDF / "IR-00_index.pdf")
    manifest_path.write_text(json.dumps({"sheets": ordered, "failures": failures}, indent=2), encoding="utf-8")
    print(f"\nBuilt {len(rows)} models, {len(failures)} failures.")
    if failures:
        print("Failed:", ", ".join(failures))
        sys.exit(1)


if __name__ == "__main__":
    main()
