"""Engineering calculations and operations documents for Revision F.

Calculations are design checks. The localization plot is a simulation.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.platypus import Image, KeepTogether, SimpleDocTemplate, Spacer, Table, TableStyle  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "software"))
sys.path.insert(0, str(HERE))

from build_paper import BAND, INK, RULE, P, bullets, styles  # noqa: E402
from inspectkit import physics  # noqa: E402
from inspectkit.cli import design_checks  # noqa: E402
from inspectkit.fleet import FLEET  # noqa: E402
from inspectkit.planner import Asset, plan  # noqa: E402
from inspectkit.records import DEFECT_CODES  # noqa: E402
from inspectkit.safety import Limits  # noqa: E402
from inspectkit.simulate import run_survey  # noqa: E402

TMP = ROOT / "tmp" / "pdfs"


def footer(label):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.4)
        canvas.line(18 * mm, A4[1] - 14 * mm, A4[0] - 18 * mm, A4[1] - 14 * mm)
        canvas.line(18 * mm, 12 * mm, A4[0] - 18 * mm, 12 * mm)
        canvas.setFont("Times-Italic", 8)
        canvas.setFillColor(INK)
        canvas.drawString(18 * mm, A4[1] - 12 * mm, label)
        canvas.drawRightString(A4[0] - 18 * mm, A4[1] - 12 * mm, "Revision F, 28 December 2026")
        canvas.setFont("Times-Roman", 8)
        canvas.drawString(18 * mm, 8 * mm, "Punya Malaiya Jain  ·  IIT Madras")
        canvas.drawRightString(A4[0] - 18 * mm, 8 * mm, str(doc.page))
        canvas.restoreState()

    return draw


def table(st, header, rows, widths):
    data = [[P(h, st["cellb"]) for h in header]] + [[P(str(c), st["cell"]) for c in r] for r in rows]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BAND),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.25, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return t


def title(st, kicker, text, meta):
    return [
        Spacer(1, 6 * mm),
        P(kicker, st["kicker"]),
        Spacer(1, 3 * mm),
        P(text, st["title"]),
        P("Punya Malaiya Jain", st["author"]),
        P("Indian Institute of Technology Madras", st["author"]),
        Spacer(1, 2 * mm),
        P(meta, st["meta"]),
    ]


def write(path, story, label):
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=20 * mm, bottomMargin=18 * mm, title=label, author="Punya Malaiya Jain")
    doc.build(story, onFirstPage=footer(label), onLaterPages=footer(label))
    print(path)


def plots(sim):
    TMP.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7, 3))
    bends = list(range(0, 13))
    for mu in (0.1, 0.2, 0.3, 0.4):
        ax.plot(bends, [physics.tether_tension(2.0, mu, b) for b in bends], label=f"mu = {mu}")
    ax.axhline(40, color="black", ls="--", lw=0.8, label="40 N traction")
    ax.set_yscale("log")
    ax.set_xlabel("Number of 90 degree bends")
    ax.set_ylabel("Tether tension (N)")
    ax.legend(fontsize=7, frameon=False)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(TMP / "capstan.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 3))
    t = sim.truth
    ax.plot(t, [o - x for o, x in zip(sim.odometry, t)], label="Wheel odometry error")
    err = [e - x for e, x in zip(sim.estimate, t)]
    ax.plot(t, err, label="Filter error")
    ax.fill_between(t, [e - 2 * s for e, s in zip(err, sim.sigma)], [e + 2 * s for e, s in zip(err, sim.sigma)],
                    alpha=0.25, color="C1", label="Filter 2 sigma")
    ax.set_xlabel("True chainage (m)")
    ax.set_ylabel("Error (m)")
    ax.legend(fontsize=7, frameon=False)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(TMP / "chainage.png", dpi=160)
    plt.close(fig)


def image(name, caption, st):
    return KeepTogether([Image(str(TMP / name), width=168 * mm, height=72 * mm), P(caption, st["caption"])])


def calculations():
    st = styles()
    c = design_checks()
    sim = run_survey()
    plots(sim)
    m = sim.metrics()
    s = title(st, "DESIGN CALCULATIONS  ·  NOT MEASUREMENTS", "Engineering calculations for the inspection robots",
              "28 December 2026. Computed with software/inspectkit. Not peer reviewed.")
    s.append(P("1. Purpose", st["h1"]))
    s.append(P("This document turns the inequalities in the design survey into numbers. Each input is a design "
               "assumption. Each output is a check on whether a layout is plausible. None of it has been measured "
               "on hardware. The code that produces these numbers is in software/inspectkit/physics.py and "
               "software/inspectkit/cli.py.", st["body"]))

    s.append(P("2. Relations used", st["h1"]))
    s.append(table(st, ["Quantity", "Relation"], [
        ["Traction limit", "F = mu N"],
        ["Wall-press force per arm", "N = SF (m g + F_tether) / (mu n)"],
        ["Magnet normal force on a vertical wall", "N = SF (m g + F_drag) / mu"],
        ["Suction hold", "F = dP A"],
        ["Tether capstan", "T_out / T_in = exp(mu theta)"],
        ["TE11 cutoff", "f_c = 1.841 c / (pi D)"],
        ["Drag", "F = 0.5 rho Cd A v^2"],
        ["Hover power", "P = T^1.5 / sqrt(2 rho A) / FM"],
        ["Ground sample distance", "GSD = 2 R tan(FOV/2) / pixels"],
        ["Press-brake force", "F = 1.42 UTS L t^2 / V"],
    ], [70, 100]))
    s.append(P("Table 1. Relations implemented in inspectkit.physics.", st["caption"]))

    s.append(P("3. Worked checks", st["h1"]))
    s.append(table(st, ["Machine", "Inputs", "Result", "Reading"], [
        ["Stack", "10 kg, mu 0.4, 20 N tether, SF 1.5, 6 arms", f"{c['stack_arm_force_n']} N per arm", "Small linear actuator"],
        ["Tower", "9 kg, mu 0.5, 10 N drag, SF 2", f"{c['tower_magnet_shear_n']:.0f} N total", "About 100 N per wheel"],
        ["Flood", "0.3 m/s, 0.075 m2, Cd 1.0", f"{c['flood_drag_n']} N drag", "Small thrusters suffice"],
        ["Flood", "30 m depth", f"{c['flood_pressure_kpa']} kPa", "Housing and seal rating"],
        ["Riser", "1.2 kg, four 96 mm rotors, FM 0.6", f"{c['riser_hover_w']:.0f} W hover", "Endurance is tight"],
        ["Gallery", "0.5 m range, 60 deg, 3840 px", f"{c['gallery_gsd_mm']} mm/px", "0.3 mm crack is two pixels"],
        ["Bore", "300 m water, 60 mm tube, 3 mm wall", f"{c['bore_hoop_mpa']} MPa hoop", "Buckling still to check"],
        ["Elbow", "2 N base, mu 0.2, ten bends", f"{c['elbow_tether_n']} N", "Above 40 N traction"],
        ["Elbow", "2 N base, mu 0.2, 40 N limit", f"{c['elbow_max_bends']} bends", "Range limit in bends"],
        ["Radio", "600 mm metal pipe", f"{c['te11_600mm_mhz']:.0f} MHz", "UHF propagates"],
        ["Radio", "100 mm metal pipe", f"{c['te11_100mm_mhz']:.0f} MHz", "Use the tether"],
        ["MF-07", "0.8 m of 3 mm 6061, 24 mm die", f"{c['brake_force_kn']:.0f} kN", "Inside 150 kN rating"],
    ], [20, 62, 36, 52]))
    s.append(P("Table 2. Worked design checks.", st["caption"]))

    s.append(P("4. Tether drag around bends", st["h1"]))
    s.append(P("Tension grows exponentially with the total wrap angle. Halving the friction coefficient doubles the "
               "number of bends a crawler can pass. This is why the tether sheath is treated as a locomotion part.",
               st["body"]))
    s.append(image("capstan.png", "Figure 1. Calculated tether tension against the number of 90 degree bends, "
                   "starting from 2 N.", st))

    s.append(P("5. Access fit", st["h1"]))
    s.append(P("A rectangular section passes a round opening when its diagonal is smaller than the opening. "
               "Table 3 checks a few layouts against their stated access.", st["body"]))
    fits = [("Section, stowed", 340, 183, 450), ("Bay", 160, 112, 450), ("Duct", 168, 118, 220),
            ("Flood", 332, 226, 450), ("Main", 106, 100, 200), ("Sump-C", 560, 356, 600)]
    rows = []
    for name, w, h, o in fits:
        d = math.hypot(w, h)
        rows.append([name, f"{w} x {h}", f"{d:.0f}", o, "Passes" if d <= o else "Diagonal exceeds opening"])
    s.append(table(st, ["Machine", "Section, mm", "Diagonal, mm", "Opening, mm", "Result"], rows, [34, 30, 28, 26, 52]))
    s.append(P("Table 3. Diagonal fit of the layout bounding section. A bounding box overstates the section of a "
               "rounded body.", st["caption"]))
    s.append(P("Sump-C's bounding diagonal is larger than a 600 mm round opening. The layout would need rounded "
               "corners, a folded pose, or an oval manhole. This is an open item.", st["body"]))

    s.append(P("6. Chainage simulation", st["h1"]))
    s.append(P("The simulation drives a robot 60 m with about 12 percent wheel slip. The filter receives a noisy "
               "payout reading every 2 m and a joint event every 6 m. The measurements are generated from the same "
               "model the filter assumes, so the result shows that the implementation works. It is not evidence of "
               "field accuracy.", st["body"]))
    s.append(image("chainage.png", "Figure 2. Simulated position error. Simulation only.", st))
    s.append(bullets([
        f"Simulated odometry RMS error: {m['odometry_rmse_m']} m.",
        f"Simulated filter RMS error: {m['filter_rmse_m']} m.",
        f"Simulated batch-smoothed RMS error: {m['smoothed_rmse_m']} m.",
        f"Share of simulated steps inside two standard deviations: {m['within_2_sigma'] * 100:.1f} percent.",
    ], st["body"]))

    s.append(P("7. Limits", st["h1"]))
    s.append(bullets([
        "Friction coefficients, masses, and drag coefficients are assumptions.",
        "Thin-wall and momentum-theory formulas are first estimates.",
        "The simulation is synthetic and optimistic.",
    ], st["body"]))
    write(HERE / "engineering-calculations.pdf", s, "Engineering calculations")


def operations():
    st = styles()
    s = title(st, "OPERATIONS AND VALIDATION PLAN  ·  NOT A SITE PROCEDURE",
              "Operations and validation plan for the inspection robots",
              "28 December 2026. A plan for a future build. No trial has been run.")
    s.append(P("1. Scope", st["h1"]))
    s.append(P("This plan describes how the machines would be chosen, deployed, and checked. It is a design-stage "
               "plan. A real deployment needs the asset owner's permit system, confined-space rules, and any "
               "hazardous-area certification.", st["body"]))

    s.append(P("2. Fleet", st["h1"]))
    rows = [[r.sheet, r.name, r.role, r.locomotion.replace("_", " "), f"{r.min_access_mm}", f"{r.range_m:g}", r.power]
            for r in FLEET]
    s.append(table(st, ["Sheet", "Name", "Role", "Motion", "Min access, mm", "Range, m", "Power"], rows,
                   [15, 20, 50, 22, 22, 18, 23]))
    s.append(P("Table 1. Fleet catalog used by the planner. Access and range are design targets.", st["caption"]))

    s.append(P("3. Choosing a machine", st["h1"]))
    s.append(P("The planner rejects a machine when the asset type, access size, water condition, hazard class, or "
               "requested defects do not match. It then ranks the rest by fit and defect coverage.", st["body"]))
    examples = [
        ("Wet culvert, 600 mm, 120 m", Asset("EX-1", "culvert", 600, 120, "wet", ("DEF", "SED"))),
        ("Flooded culvert, 600 mm, 80 m", Asset("EX-2", "culvert", 600, 80, "flooded")),
        ("Manhole, 600 mm, 8 m", Asset("EX-3", "manhole", 600, 8, "wet")),
        ("Hydrocarbon tank, hazardous", Asset("EX-4", "hydrocarbon_tank", 600, 30, "wet", hazardous=True)),
        ("Ballast tank, not gas-freed", Asset("EX-5", "ballast", 600, 30, hazardous=True)),
    ]
    rows = []
    for label, a in examples:
        p = plan(a)
        rows.append([label, p["robot"] or "None", f"{p['duration_h']} h" if p["robot"] else "-",
                     ", ".join(x.split()[0] for x in p.get("support", [])) or p["rejected"][0]["blockers"][0]])
    s.append(table(st, ["Example asset", "Machine", "Estimated time", "Support or reason"], rows, [55, 25, 28, 62]))
    s.append(P("Table 2. Planner output for example assets. Times assume the catalog speed and 30 min setup per leg.",
               st["caption"]))

    s.append(P("4. Survey sequence", st["h1"]))
    s.append(bullets([
        "Before: confirm the permit, isolate the asset, test the atmosphere, check calibrations, and zero the payout encoder.",
        "Deploy: use the ramp or davit, attach the retrieval line, and confirm the link.",
        "Survey: drive at the scanning speed, stop at defects, and log each record with its uncertainty.",
        "Retrieve: bring the robot back, wash it down, and inspect seals and wheels.",
        "After: validate the records, compare with the previous survey, and file the report.",
    ], st["body"]))

    lim = Limits()
    s.append(P("5. Safety monitor defaults", st["h1"]))
    s.append(table(st, ["Condition", "Default limit", "Action"], [
        ["Oxygen", f"{lim.o2_min} to {lim.o2_max} percent", "Hold"],
        ["Flammable gas", f"{lim.lel_max:g} percent LEL", "Stop, unless hazardous-area rated"],
        ["Hydrogen sulphide", f"{lim.h2s_max:g} ppm", "Hold"],
        ["Carbon monoxide", f"{lim.co_max:g} ppm", "Hold"],
        ["Tether tension", f"{lim.tension_max:g} N", "Stop"],
        ["Battery", f"{lim.battery_min:g} percent", "Return"],
        ["Position uncertainty", f"{lim.uncertainty_max:g} m", "Hold"],
        ["Link age", f"{lim.link_timeout_s:g} s", "Stop"],
        ["Water in hull", "Any", "Return"],
    ], [50, 55, 65]))
    s.append(P("Table 3. Defaults in inspectkit.safety. A site procedure overrides them.", st["caption"]))

    s.append(P("6. Records", st["h1"]))
    s.append(P("Every record carries an asset id, chainage, uncertainty, a timestamp with time zone, the sensor, a "
               "value with its unit, and a calibration that is in date. Records missing any of these are rejected.",
               st["body"]))
    s.append(table(st, ["Code", "Meaning"], list(DEFECT_CODES.items()), [30, 140]))
    s.append(P("Table 4. Study defect codes. These are not EN 13508-2 or PACP codes.", st["caption"]))

    s.append(P("7. Validation plan", st["h1"]))
    s.append(table(st, ["Stage", "Where", "What is checked", "Proposed pass criterion"], [
        ["Bench", "MF-06", "Payout count and dead pull", "Count within 0.5 percent of tape; pull below break strength"],
        ["Localization", "TR-03", "Chainage estimate", "Error inside published uncertainty at each station"],
        ["Bends", "TR-01", "Elbow through bends and tee", "Ten runs each and a power-off pull-out"],
        ["Adhesion", "TR-02", "Hold on four surfaces and angles", "Worst surface exceeds requirement"],
        ["Sealing", "Tank", "Hull ingress", "No water after one hour at rated depth"],
        ["Recovery", "FS-06", "Pull-out of a powered-off robot", "Robot recovered with gears intact"],
        ["Field", "Owner's asset", "Full survey against a known defect", "Defect found within 0.3 m"],
    ], [24, 24, 52, 70]))
    s.append(P("Table 5. Proposed validation stages. None has been carried out.", st["caption"]))

    s.append(P("8. Risks", st["h1"]))
    s.append(table(st, ["Risk", "Mitigation in the design"], [
        ["Robot stuck inside the asset", "Tether or recovery line, clutch or freewheel, recovery winch"],
        ["Loss of adhesion", "Permanent magnets, redundant suction cups, safety line"],
        ["Ignition in a hazardous space", "Hydraulic Sump-C with the power pack outside; others refused entry"],
        ["Wrong defect location", "Chainage filter with published uncertainty"],
        ["Contamination between assets", "Wash-down tray and disinfection"],
        ["Stale calibration", "Record validation rejects expired calibration"],
    ], [60, 110]))
    s.append(P("Table 6. Main risks and the design response.", st["caption"]))
    write(HERE / "operations-and-validation.pdf", s, "Operations and validation plan")


if __name__ == "__main__":
    calculations()
    operations()
