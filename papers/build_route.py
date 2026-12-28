"""Manufacturing route for the inspection-robot design study.

This is a design route from wrought stock. It is not a qualified process,
a shop traveller, or a record of built hardware.
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))

from expansion import BUILDERS as EXPANSION_BUILDERS  # noqa: E402
from machines import BUILDERS as MACHINE_BUILDERS  # noqa: E402
from robots import BUILDERS as ROBOT_BUILDERS  # noqa: E402
from support import BUILDERS as SUPPORT_BUILDERS  # noqa: E402

OUT = Path(__file__).resolve().parent / "manufacturing-route.pdf"

INK = colors.HexColor("#1c2430")
RULE = colors.HexColor("#c5cdd6")
HEAD = colors.HexColor("#243044")
BAND = colors.HexColor("#eef2f6")

BOUGHT_EXACT = {
    "battery",
    "camera",
    "camera lens",
    "forward camera",
    "head camera",
    "inspection camera",
    "mast camera",
    "mast camera lens",
    "pan-tilt camera",
    "thermal camera head",
    "thermal lens",
    "visible lens",
    "water camera",
    "lamp",
    "drive motor",
    "track motor",
    "spindle motor",
    "agitator motor",
    "series-elastic motor",
    "front bearing",
    "rear bearing",
    "front axle yaw bearing",
    "payout encoder",
    "tether load cell",
    "leak hydrophone",
    "sonde",
    "sonde coil",
    "control thermocouple",
    "cut-out thermocouple",
    "temperature controller",
    "mains switch",
    "spring scale",
    "reference tape",
    "calibration weight",
    "band blade",
    "band blade, cutting run",
    "suction cup",
    "wound tether",
    "kanthal element",
    "elastomer element",
    "grouser track lh",
    "grouser track rh",
    "drive belt",
    "pencil ut probe",
    "iris or ect probe",
    "ultrasonic wheel probe",
    "spot thickness probe",
    "cp half-cell",
    "permanent magnet pad",
    "permanent magnet ring",
    "profiling sonar",
    "profiling sonar head",
    "silt sonar",
    "laser profiler",
    "mapping lidar",
    "navigation lidar",
    "acoustic range transducer",
    "particle counter",
    "co2 cell",
    "gas module",
    "gas module o2 lel h2s co",
    "wire spool",
    "three-jaw chuck",
    "magnetic wheel tire",
    "dredge pump",
    "hydraulic manifold",
    "hydraulic coupling",
    "rear camera",
    "forward camera lens",
    "rear camera lens",
    "thermography head",
    "tubesheet camera",
    "humidity sensor",
    "raking light",
    "close-up camera",
    "scanning sonar",
    "buoyancy foam",
    "thruster",
    "imaging sonar",
    "depth sensor",
    "gpr antenna",
    "impact-echo solenoid",
    "data logger",
    "rotor motor",
    "rotor disc",
    "2d lidar",
    "downward camera",
    "arm actuator",
    "drive wheel",
    "drive roller",
    "laser ring",
    "pan bearing",
    "dust and gas sensor",
    "weld probe",
    "weld tracker",
    "probe electronics",
    "laser caliper",
    "moisture probe",
    "conductivity cell",
    "ut shoe",
    "display",
    "joystick",
    "emergency stop",
    "keypad",
    "tether connector",
    "hoist line",
    "drain valve",
    "spray nozzle",
    "caster",
    "hydraulic pump",
    "oil cooler",
    "pressure gauge",
    "clear pipe",
    "clear bend",
    "clear tee branch",
    "pull-off load cell",
    "hydraulic ram",
    "hydraulic power unit",
    "tig welder",
    "argon cylinder",
    "fume hood",
    "toggle clamp",
    "tig torch",
}


def styles():
    base = getSampleStyleSheet()
    return {
        "kicker": ParagraphStyle(
            "kicker", parent=base["Normal"], fontName="Times-Bold", fontSize=9,
            leading=12, alignment=TA_CENTER, textColor=HEAD,
        ),
        "title": ParagraphStyle(
            "title", parent=base["Title"], fontName="Times-Bold", fontSize=16,
            leading=20, alignment=TA_CENTER, textColor=INK, spaceAfter=6,
        ),
        "author": ParagraphStyle(
            "author", parent=base["Normal"], fontName="Times-Roman", fontSize=11,
            leading=14, alignment=TA_CENTER, textColor=INK,
        ),
        "meta": ParagraphStyle(
            "meta", parent=base["Normal"], fontName="Times-Italic", fontSize=9,
            leading=12, alignment=TA_CENTER, textColor=colors.HexColor("#3d4a5c"),
            spaceAfter=10,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName="Times-Bold", fontSize=12.5,
            leading=16, textColor=HEAD, spaceBefore=11, spaceAfter=5,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Times-Bold", fontSize=11,
            leading=14, textColor=HEAD, spaceBefore=8, spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="Times-Roman", fontSize=10,
            leading=13.2, alignment=TA_JUSTIFY, textColor=INK, spaceAfter=6,
        ),
        "cell": ParagraphStyle(
            "cell", parent=base["Normal"], fontName="Times-Roman", fontSize=7.4,
            leading=9.2, textColor=INK,
        ),
        "cellb": ParagraphStyle(
            "cellb", parent=base["Normal"], fontName="Times-Bold", fontSize=7.4,
            leading=9.2, textColor=INK,
        ),
        "caption": ParagraphStyle(
            "caption", parent=base["Normal"], fontName="Times-Italic", fontSize=8.5,
            leading=11, alignment=TA_LEFT, textColor=INK, spaceBefore=2, spaceAfter=8,
        ),
    }


def P(text, style):
    return Paragraph(text, style)


def bullets(items, style):
    return ListFlowable(
        [ListItem(P(item, style), leftIndent=12) for item in items],
        bulletType="bullet",
        start="-",
        leftIndent=16,
        bulletFontName="Times-Roman",
        bulletFontSize=9,
        spaceAfter=6,
    )


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.4)
    canvas.line(18 * mm, A4[1] - 14 * mm, A4[0] - 18 * mm, A4[1] - 14 * mm)
    canvas.line(18 * mm, 12 * mm, A4[0] - 18 * mm, 12 * mm)
    canvas.setFont("Times-Roman", 8)
    canvas.setFillColor(HEAD)
    canvas.drawString(18 * mm, A4[1] - 11 * mm, "Manufacturing route")
    canvas.drawRightString(A4[0] - 18 * mm, A4[1] - 11 * mm, "Design route, 28 December 2026")
    canvas.drawString(18 * mm, 7 * mm, "Punya Malaiya Jain  ·  IIT Madras")
    canvas.drawRightString(A4[0] - 18 * mm, 7 * mm, str(doc.page))
    canvas.restoreState()


def is_bought(desc: str) -> bool:
    key = desc.lower()
    return key in BOUGHT_EXACT or key.startswith("reference ")


def body_groups(model):
    made = Counter()
    bought = Counter()
    for _name, _shape, _color, desc in model.parts:
        (bought if is_bought(desc) else made)[desc] += 1
    return made, bought


def counted(counter: Counter) -> str:
    if not counter:
        return "None named on this layout."
    parts = []
    for desc, n in counter.items():
        parts.append(desc if n == 1 else f"{desc} x{n}")
    return "; ".join(parts)


def component_table(st):
    rows = [[
        P("Sheet", st["cellb"]),
        P("Made from stock", st["cellb"]),
        P("Bought", st["cellb"]),
    ]]
    for stem, builder in [*ROBOT_BUILDERS, *EXPANSION_BUILDERS, *SUPPORT_BUILDERS, *MACHINE_BUILDERS]:
        model = builder()
        made, bought = body_groups(model)
        rows.append([
            P(f"{model.number}<br/>{model.title}", st["cell"]),
            P(counted(made), st["cell"]),
            P(counted(bought), st["cell"]),
        ])
    table = Table(rows, colWidths=[38 * mm, 78 * mm, 54 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BAND),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.25, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7f9fb")]),
    ]))
    return table


def build():
    st = styles()
    story = []
    story.append(Spacer(1, 6 * mm))
    story.append(P("DESIGN ROUTE  ·  NOT A QUALIFIED PROCESS", st["kicker"]))
    story.append(Spacer(1, 3 * mm))
    story.append(P("From wrought stock to a finished inspection machine", st["title"]))
    story.append(P("Punya Malaiya Jain", st["author"]))
    story.append(P("Indian Institute of Technology Madras", st["author"]))
    story.append(Spacer(1, 2 * mm))
    story.append(P(
        "28 December 2026, Revision F. Companion to the design study. Not a shop traveller.",
        st["meta"],
    ))

    story.append(P("1. What this route is", st["h1"]))
    story.append(P(
        "Raw material here means wrought stock: 6061 bar and plate, steel rod, and "
        "stainless basket stock. It does not mean ore. The route exists so each "
        "inspection machine can be made with a short set of shop machines. A process "
        "that the machines do not need was left out. Bearings, motors, cameras, "
        "encoders, tether, music wire, Kanthal, magnets, and the saw band stay bought.",
        st["body"],
    ))
    story.append(P(
        "The layout sheets are marked DESIGN LAYOUT, NOT FOR MANUFACTURE. This route "
        "says which operations those layouts imply. It does not add tolerances, a "
        "fastener schedule, or a bill that a shop can release. No machine in the study "
        "has been built. The temperatures and times below are the cycles written on "
        "the furnace and lathe sheets. They are design checks, not furnace logs.",
        st["body"],
    ))

    story.append(P("2. Stepwise method", st["h1"]))
    story.append(bullets([
        "Write the machine from the layout: which bodies are turned, which are plate, and which stay bought.",
        "Cut stock on the cutoff saw, MF-01. Leave stock on every face the lathe will finish. Capacity is 40 mm bar, 32 mm plate, and a 680 x 420 mm blank.",
        "Rough-turn and bore on the bench lathe, MF-02. Leave 0.5 mm on diameters that will mate.",
        "Drill from the tailstock. Tap on the same lathe. Wind springs on the mandrel, MF-05, chucked in the lathe.",
        "Fold sheet blanks on the press brake, MF-07, while the 6061 is still soft.",
        "Tack and weld folded panels and frame members on the weld bench, MF-08.",
        "Solution-treat 6061 in the furnace, MF-03, then quench in MF-04 within 15 s.",
        "Age the quenched 6061 the same day. Do not leave W-temper parts overnight.",
        "Finish-turn mating diameters after age: module outside, bearing seats, drum bore.",
        "Stress-relieve coiled music wire, then recheck the 15 N arm force.",
        "Fit bought bearings, motors, sensors, and tether. Seal the hull the layout shows as sealed.",
        "Prove the build on MF-06: ten drum turns against the tape, then a dead pull with the robot powered off.",
    ], st["body"]))

    story.append(P("3. Processes", st["h1"]))
    story.append(bullets([
        "Cutoff. First cut. No coolant on these short cuts. Brush swarf off; do not wash it into the lathe ways.",
        "Turning and boring. The only machine-tool process. Swing 460 mm, between centres 560 mm.",
        "Drilling and tapping. From the tailstock, on the same spindle.",
        "Spring winding. 0.8 mm music wire on a 4 mm mandrel, one wire diameter of pitch per turn.",
        "Bending. Air bend up to 3 mm 6061 sheet on an 800 mm bed, before heat treatment.",
        "Welding. AC TIG for aluminium. Weld before the final heat treatment where the part fits the furnace.",
        "Solution treatment. 6061 at 530 C for 45 min for these sections.",
        "Quench. Water below 27 C, about 170 litres, paddle running. Transfer under 15 s. The tank takes the 640 mm hull.",
        "Age. 177 C for 8 h, then air cool.",
        "Spring relief. ASTM A228 at 232 C for 30 min, then air cool.",
        "Finish turn. After age, not before.",
        "Assembly and seal. Bought parts go in after the mating diameters are finished.",
        "Proof. Length count, then pull. A peak above the tether break strength rejects the build.",
    ], st["body"]))

    story.append(P("4. Machines", st["h1"]))
    story.append(P(
        "Eight shop machines cover the route. Each one is a layout assembly with STEP, "
        "STL, a first-angle sheet, DXF, and a FreeCAD document.",
        st["body"],
    ))
    story.append(bullets([
        "MF-01 cutoff saw. First cut. Bought band, 16 mm wide. Two 280 mm wheels. Screw vise. Capacity 40 mm bar, 32 mm plate, blank 680 x 420 mm.",
        "MF-02 bench lathe. Turns, bores, drills, taps, and winds springs. Swing 460 mm, between centres 560 mm, spindle 40 mm, bearings 120 mm apart. A roughing cut in 6061, 1 mm deep at 0.2 mm per revolution, is about 150 N. The bed is a 280 x 140 mm box so that cut does not move the tool by a useful amount.",
        "MF-03 furnace. Chamber 700 x 460 x 240 mm, 70 mm firebrick, Tmax 650 C, two K-type thermocouples. One controls. The second cuts power if the controller fails. The chamber takes the 640 x 400 x 150 mm hull blank and the 210 mm cutter drum.",
        "MF-04 quench tank. Sits at the furnace door. Tank 820 x 540 x 420 mm, about 170 litres. Stainless basket goes into the furnace with the parts and takes the 640 mm hull.",
        "MF-05 spring mandrel and guide. Chucks in the lathe. Tension pad and pitch screw.",
        "MF-06 calibration and pull stand. Steel tape 2 m, scale to 250 N, weights 1, 2, 5, and 10 N.",
        "MF-07 sheet press brake. 800 mm bed, 3 mm 6061 sheet, about 150 kN from two hydraulic rams. An air bend of 0.8 m of 3 mm sheet over a 24 mm die is estimated at about 132 kN.",
        "MF-08 weld and fixture bench. 1200 x 800 mm steel table, TIG welder, argon, screen, and fume hood.",
    ], st["body"]))

    story.append(P("5. Stock and capacity", st["h1"]))
    story.append(P(
        "The shop machines are sized to the measured layout blanks, not to the earlier "
        "small shop. Largest made blanks on the robot layouts: hydraulic body "
        "640 x 400 x 150 mm, deck hull 620 x 400 x 140 mm, pressure hull "
        "560 x 340 x 120 mm, mast inner tube 540 x 26 x 26 mm, dredge drive axle "
        "470 x 28 x 28 mm, reel flange 340 x 340 x 12 mm, tubesheet coupon "
        "360 x 280 x 32 mm, Ward mobile base 420 mm diameter, cutter drum 210 mm across the teeth. "
        "The saw takes a 680 x 420 mm blank and 32 mm plate. "
        "The lathe swing is 460 mm and the distance between centres is 560 mm. "
        "The furnace chamber is 700 x 460 x 240 mm. The quench basket is 680 x 440 mm.",
        st["body"],
    ))
    story.append(P(
        "Those four capacities cover the robot blanks above. The reference cable "
        "jacket, 760 x 80 x 80 mm, and the reference elbow and tee are bought test "
        "articles. They are not robot structure and they are not cut or heat-treated "
        "on these machines. Shop frames larger than the saw blank, including the "
        "lathe bed and the furnace case, are bought as cut plate and bar. The saw "
        "is sized for the robot stock.",
        st["body"],
    ))
    story.append(P(
        "The Revision F robots, IR-23 to IR-32, were laid out inside the same capacities. "
        "The largest new made bodies are the Pile clamp half-rings, about 562 x 260 x 30 mm, "
        "and the Stack spine, 420 mm long. Frames on the field-support equipment, FS-01 to "
        "FS-06, and the test rigs, TR-01 to TR-03, that exceed the saw blank are bought as "
        "cut stock, like the shop frames.",
        st["body"],
    ))

    story.append(P("6. Heat treatment", st["h1"]))
    story.append(P(
        "6061 is bought as wrought stock and finished to T6 in this shop. Solution "
        "treat at 530 C for 45 min, quench in under 15 s into water below 27 C, then "
        "age at 177 C for 8 h. The paddle breaks the vapour film. A still quench of a "
        "hot tray makes a soft skin and a hard core. Finish-turn mating diameters after "
        "age. Music wire is not aged with the aluminium. After coiling it is "
        "stress-relieved at 232 C for 30 min, because the coil moves, and the 15 N arm "
        "force is checked again.",
        st["body"],
    ))

    story.append(P("7. Components", st["h1"]))
    story.append(P(
        "Table 1 lists the named bodies on each layout. A body is marked bought when "
        "its layout name is a catalogue item used by the route: a motor, bearing, "
        "camera, sensor, magnet, track, tether, or similar. Every "
        "other named body is treated as made from stock. Repeated labels are counted. "
        "This is a layout inventory, not a released bill of materials. Fasteners are "
        "not on the layouts and are not added here.",
        st["body"],
    ))
    story.append(component_table(st))
    story.append(P(
        "Table 1. Named layout bodies, grouped as made from stock or bought.",
        st["caption"],
    ))

    story.append(P("8. Build order", st["h1"]))
    story.append(P(
        "If these machines are built rather than only argued, the order in the design "
        "survey still holds: Chainage, Elbow, Section, Bay or Diaphragm, Index, Sump-B "
        "then Sump-C, then Skin, Dredge, and Void. Sheath as a robot is last. The shop "
        "machines come before the first robot part: saw, lathe, furnace, quench tank, "
        "spring tool, press brake, weld bench, then the proof stand. The Chainage bench, "
        "elbow course, and adhesion rig are built alongside the first robots they test.",
        st["body"],
    ))

    story.append(KeepTogether([
        P("9. Limits", st["h1"]),
        bullets([
            "No furnace cycle, quench, or pull in this route has been run for this study.",
            "The 150 N lathe cut and the heat-treatment times are design checks.",
            "Layout bodies are named solids. They are not finished part drawings.",
            "Bought items are named only where the layout names them. A real build will add wire, seals, and fasteners that the layouts omit.",
            "This draft has not been peer reviewed.",
        ], st["body"]),
    ]))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title="From wrought stock to a finished inspection machine",
        author="Punya Malaiya Jain",
    )
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(OUT)


if __name__ == "__main__":
    build()
