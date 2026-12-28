"""Command line for inspectkit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import physics
from .fleet import FLEET, asset_types
from .planner import Asset, plan
from .records import Survey
from .simulate import run_survey


def design_checks() -> dict:
    """Worked checks for the Revision F machines."""
    return {
        "stack_arm_force_n": round(physics.wall_press_force(10, 0.4, tether_drag=20, arms=6), 1),
        "tower_magnet_shear_n": round(physics.magnet_shear_required(9, 0.5, drag=10), 1),
        "flood_drag_n": round(physics.drag_force(0.3, 0.332 * 0.226, cd=1.0), 2),
        "flood_pressure_kpa": round(physics.hydrostatic_pressure(30) / 1000, 1),
        "riser_hover_w": round(physics.hover_power(1.2, 0.096, 4), 1),
        "gallery_gsd_mm": round(physics.ground_sample_distance(0.5, 60, 3840) * 1000, 3),
        "elbow_tether_n": round(physics.tether_tension(2.0, 0.2, 10), 1),
        "elbow_max_bends": physics.max_bends(2.0, 0.2, 40.0),
        "te11_600mm_mhz": round(physics.te11_cutoff(0.6) / 1e6, 0),
        "te11_100mm_mhz": round(physics.te11_cutoff(0.1) / 1e6, 0),
        "brake_force_kn": round(physics.bend_force(0.8, 0.003, 0.024) / 1000, 0),
        "bore_hoop_mpa": round(physics.hoop_stress(physics.hydrostatic_pressure(300), 0.06, 0.003) / 1e6, 1),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="inspectkit", description="Inspection-robot design tools")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fleet", help="list machines")
    sub.add_parser("checks", help="print worked design checks")
    p = sub.add_parser("plan", help="choose a machine for an asset")
    p.add_argument("kind", choices=asset_types())
    p.add_argument("--access", type=float, required=True, help="access opening in mm")
    p.add_argument("--length", type=float, required=True, help="asset length in m")
    p.add_argument("--water", default="dry", choices=("dry", "wet", "flooded"))
    p.add_argument("--defects", default="", help="comma-separated defect codes")
    p.add_argument("--hazardous", action="store_true")
    p.add_argument("--bends", type=int, default=0)
    p.add_argument("--metal", action="store_true")
    p.add_argument("--id", default="ASSET-001")
    s = sub.add_parser("simulate", help="run a synthetic survey")
    s.add_argument("--robot", default="Section")
    s.add_argument("--length", type=float, default=60.0)
    s.add_argument("--slip", type=float, default=0.12)
    s.add_argument("--seed", type=int, default=7)
    s.add_argument("--out", type=Path, help="folder for survey.json and survey.csv")
    v = sub.add_parser("validate", help="check a survey JSON file")
    v.add_argument("path", type=Path)
    args = parser.parse_args(argv)

    if args.cmd == "fleet":
        for r in FLEET:
            print(f"{r.sheet}  {r.name:<10} {r.role:<34} {r.locomotion}")
        return 0
    if args.cmd == "checks":
        print(json.dumps(design_checks(), indent=2))
        return 0
    if args.cmd == "plan":
        defects = tuple(d.strip().upper() for d in args.defects.split(",") if d.strip())
        asset = Asset(args.id, args.kind, args.access, args.length, args.water, defects, args.hazardous, args.bends, args.metal)
        print(json.dumps(plan(asset), indent=2))
        return 0
    if args.cmd == "simulate":
        result = run_survey(args.robot, args.length, slip=args.slip, seed=args.seed)
        if args.out:
            args.out.mkdir(parents=True, exist_ok=True)
            result.survey.save(args.out / "survey.json")
            (args.out / "survey.csv").write_text(result.survey.to_csv(), encoding="utf-8")
        print(json.dumps({"metrics": result.metrics(), "survey": result.survey.summary()}, indent=2))
        return 0
    survey = Survey.from_json(args.path.read_text(encoding="utf-8"))
    bad = 0
    for i, r in enumerate(survey.records):
        for problem in r.problems():
            bad += 1
            print(f"record {i}: {problem}")
    print(f"{len(survey.records)} records, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
