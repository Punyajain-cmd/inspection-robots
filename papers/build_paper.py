"""Design-study paper for the confined-infrastructure inspection robots.

This is a layout study. It does not report experiments, built hardware, or
shop drawings.
"""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib import colors

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "cad" / "out" / "manifest.json"
DRAW = ROOT / "cad" / "out" / "drawings"
OUT = Path(__file__).resolve().parent / "inspection-robots-design-study.pdf"

INK = colors.HexColor("#1c2430")
RULE = colors.HexColor("#c5cdd6")
HEAD = colors.HexColor("#243044")
BAND = colors.HexColor("#eef2f6")


def styles():
    base = getSampleStyleSheet()
    return {
        "kicker": ParagraphStyle(
            "kicker",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=9,
            leading=12,
            alignment=TA_CENTER,
            textColor=HEAD,
            tracking=0.6,
        ),
        "title": ParagraphStyle(
            "title",
            parent=base["Title"],
            fontName="Times-Bold",
            fontSize=16,
            leading=20,
            alignment=TA_CENTER,
            textColor=INK,
            spaceAfter=6,
        ),
        "author": ParagraphStyle(
            "author",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=11,
            leading=14,
            alignment=TA_CENTER,
            textColor=INK,
        ),
        "meta": ParagraphStyle(
            "meta",
            parent=base["Normal"],
            fontName="Times-Italic",
            fontSize=9,
            leading=12,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#3d4a5c"),
            spaceAfter=10,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Times-Bold",
            fontSize=12.5,
            leading=16,
            textColor=HEAD,
            spaceBefore=12,
            spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Times-Bold",
            fontSize=11,
            leading=14,
            textColor=HEAD,
            spaceBefore=9,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=10,
            leading=13.4,
            alignment=TA_JUSTIFY,
            textColor=INK,
            spaceAfter=7,
        ),
        "abstract": ParagraphStyle(
            "abstract",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=9.5,
            leading=12.6,
            alignment=TA_JUSTIFY,
            textColor=INK,
            leftIndent=8,
            rightIndent=8,
            spaceAfter=8,
        ),
        "caption": ParagraphStyle(
            "caption",
            parent=base["Normal"],
            fontName="Times-Italic",
            fontSize=8.5,
            leading=11,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#334155"),
            spaceBefore=2,
            spaceAfter=8,
        ),
        "cell": ParagraphStyle(
            "cell",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=7.4,
            leading=9.4,
            textColor=INK,
        ),
        "cellb": ParagraphStyle(
            "cellb",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=7.4,
            leading=9.4,
            textColor=INK,
        ),
        "ref": ParagraphStyle(
            "ref",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=8.5,
            leading=11,
            leftIndent=12,
            firstLineIndent=-12,
            textColor=INK,
            spaceAfter=3,
        ),
        "footer": ParagraphStyle(
            "footer",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=8,
            textColor=colors.HexColor("#4b5563"),
        ),
    }


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.4)
    canvas.line(18 * mm, A4[1] - 14 * mm, A4[0] - 18 * mm, A4[1] - 14 * mm)
    canvas.setFont("Times-Italic", 8)
    canvas.setFillColor(colors.HexColor("#4b5563"))
    canvas.drawString(18 * mm, A4[1] - 12 * mm, "Inspection robots for confined infrastructure")
    canvas.drawRightString(A4[0] - 18 * mm, A4[1] - 12 * mm, "Design study, Revision F, 28 December 2026")
    canvas.line(18 * mm, 12 * mm, A4[0] - 18 * mm, 12 * mm)
    canvas.setFont("Times-Roman", 8)
    canvas.drawString(18 * mm, 8 * mm, "Punya Malaiya Jain  ·  IIT Madras")
    canvas.drawRightString(A4[0] - 18 * mm, 8 * mm, f"{doc.page}")
    canvas.restoreState()


def P(text, style):
    return Paragraph(text, style)


def bullets(items, style):
    return ListFlowable(
        [ListItem(Paragraph(item, style), leftIndent=8) for item in items],
        bulletType="bullet",
        start="-",
        leftIndent=14,
        bulletFontName="Times-Roman",
        bulletFontSize=9,
        spaceAfter=6,
    )


def figure(path: Path, caption: str, st, width=170 * mm):
    if not path.exists():
        return [P(f"[Missing figure: {path.name}]", st["caption"])]
    img = Image(str(path), width=width, height=width * 0.62)
    img.hAlign = "CENTER"
    return [img, P(caption, st["caption"])]


def envelope_table(st):
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rows = [[
        P("Sheet", st["cellb"]),
        P("Layout", st["cellb"]),
        P("Measured envelope, mm", st["cellb"]),
        P("Scale", st["cellb"]),
    ]]
    for sheet in data["sheets"]:
        env = f"{sheet['length']:.0f} x {sheet['width']:.0f} x {sheet['height']:.0f}"
        rows.append([
            P(sheet["number"], st["cell"]),
            P(sheet["title"], st["cell"]),
            P(env, st["cell"]),
            P(sheet["scale"], st["cell"]),
        ])
    table = Table(rows, colWidths=[22 * mm, 88 * mm, 42 * mm, 18 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BAND),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.25, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7f9fb")]),
    ]))
    return table


def build():
    st = styles()
    story = []

    story.append(Spacer(1, 8 * mm))
    story.append(P("DESIGN STUDY  ·  NOT A FIELD TRIAL", st["kicker"]))
    story.append(Spacer(1, 3 * mm))
    story.append(P(
        "Inspection robots for confined infrastructure:<br/>ten constraints, separate machines, and a shop route",
        st["title"],
    ))
    story.append(P("Punya Malaiya Jain", st["author"]))
    story.append(P("Indian Institute of Technology Madras", st["author"]))
    story.append(Spacer(1, 2 * mm))
    story.append(P(
        "25 December 2026. Expanded 28 December 2026, Revision F. Draft for public release. Not peer reviewed.",
        st["meta"],
    ))

    story.append(P("Abstract", st["h1"]))
    story.append(P(
        "Confined infrastructure is inspected today by a mixture of people, push cameras, "
        "tethered crawlers, magnetic thickness tools, and fixed sensors. The ten jobs in this "
        "study look similar only at the level of a slogan. A culvert invert, a ballast manhole, "
        "a wind-turbine bondline, a 19 mm tube, a flooded penstock, a rail possession, a drip "
        "line, a buried cable, a 90 degree elbow under 100 mm, and a hydrocarbon tank do not "
        "share a chassis, a sensor, or a certificate. This paper records a first-principles "
        "design study: the environment and the defect, what industry fields, what academia has "
        "shown, the gap, and a named machine derived from the constraint. The machines were "
        "then drawn as parametric layout assemblies, with first-angle sheets, STEP, STL, DXF, "
        "and editable FreeCAD documents. A short shop route, from wrought stock to a finished "
        "part, is included because several of the small mechanisms are not catalogue items. "
        "Revision F adds ten more machines, field-support equipment, test rigs, two shop "
        "machines, and a software package for design checks, localization, and records. "
        "Nothing in this paper is a measured field result. No robot described here has been "
        "built or tested for this study. Vendor figures are vendor claims. Academic figures "
        "are labelled as published demonstrations, simulations, or proposals. Layout envelopes "
        "are bounding boxes of the CAD solids.",
        st["abstract"],
    ))
    story.append(P(
        "<b>Keywords:</b> confined-space inspection, in-pipe robots, magnetic crawlers, "
        "chainage, tank cleaning, design layouts",
        st["abstract"],
    ))

    story.append(P("1. Scope and what this paper is not", st["h1"]))
    story.append(P(
        "The useful output of an inspection is a measurement tied to a place on an asset, "
        "good enough that someone can decide to dig, weld, plug a tube, clean, or walk away. "
        "A video with no chainage is a recording. A thickness reading with no plate number is "
        "a number. Every design below is judged on whether it can produce an asset identity, "
        "a position, a time, a sensor value, and a calibration, and on whether the vehicle can "
        "be retrieved if it dies.",
        st["body"],
    ))
    story.append(P(
        "The companion design document, Inspection-Robot-Challenges.md, is the survey. This "
        "paper is the shorter public account of the same study, plus the CAD layouts and the "
        "shop route. It does not replace a class procedure, an Ex certificate, or a shop "
        "drawing. The sheets are marked DESIGN LAYOUT, NOT FOR MANUFACTURE. They show "
        "envelopes, mechanisms, and interfaces. They do not carry a bill of materials, "
        "fastener callouts, wall-thickness callouts, or geometric tolerances.",
        st["body"],
    ))

    story.append(P("2. Shared constraints", st["h1"]))
    story.append(P(
        "Locomotion follows the surface. A pig is the right tool in a long, constant-diameter, "
        "fluid-filled line with launchers. A free wheeled vehicle is the right tool on a dry "
        "floor. Wall-pressed wheels suit a round pipe. Tracks suit silt, steps, and sludge. "
        "An inchworm suits a steel box full of diaphragms, or a very small bore. Magnets hold "
        "ferrous plate. Vacuum cups hold a composite blade and fail on oil and water. A "
        "hydrocarbon tank wants hydraulics with the electrics outside the classified volume. "
        "A gas-freed ballast tank can take an electric crawler after a gas test. Borrowing the "
        "wrong powertrain because the job is late is how people get killed.",
        st["body"],
    ))
    story.append(P(
        "Localization underground is mostly one-dimensional. Tether payout, structural events, "
        "a sonde, and acoustic range to a portal beat an unconstrained pose estimate. Wheel "
        "odometry interpolates between those fixes and is expected to slip. The shared kit is "
        "Chainage: a payout encoder, a sonde, a receiver, and a reel. The software is a "
        "particle filter on arc length, with published uncertainty.",
        st["body"],
    ))
    story.append(P(
        "A single modular robot for all ten challenges would fit none of the manholes and "
        "carry none of the certificates. The shared parts are the tether reel, the filter, "
        "the magnet foot, the track module, and the way records are written.",
        st["body"],
    ))

    story.append(P("3. The ten challenges and the machines", st["h1"]))

    story.append(P("3.1 Culverts and small tunnels: Section", st["h2"]))
    story.append(P(
        "Industry already fields sewer crawlers and culvert cameras. The culvert problem is "
        "mixed water, silt, and a section that is not a round sewer. Section is a tracked "
        "crawler with front and rear flippers. The written stowed envelope is about "
        "650 x 340 x 200 mm, so it enters a 450 mm opening. The measured stowed solid is "
        "651 x 340 x 183 mm. A mast raises the geometry sensors to the section axis, with travel to 1200 mm. Airborne "
        "geometry is a laser profiler. Underwater geometry is a profiling sonar, on the same "
        "clock. Atmosphere is logged against chainage. The operator drives. Full autonomy in "
        "unknown debris adds a blockage and does not remove the person at the portal. If the "
        "culvert is fully surcharged with no air gap, the crawl stops and a small imaging-sonar "
        "vehicle is a second payload.",
        st["body"],
    ))
    story.extend(figure(
        DRAW / "IR-01_section_stowed.png",
        "Figure 1. Section, stowed. Design layout, first-angle, millimetres. Not a shop drawing.",
        st,
    ))

    story.append(P("3.2 Hulls and ballast tanks: Plate and Bay", st["h2"]))
    story.append(P(
        "A swimming ROV is the right tool for a propeller and a poor tool for a thickness map, "
        "because it cannot hold a probe still. Plate is a deck-launched magnetic crawler for "
        "shell plating while the vessel is afloat: coating-tolerant thickness, a CP half-cell, "
        "and a record a surveyor can witness. The written envelope is about 400 x 280 x 160 mm. "
        "The measured solid is 398 x 268 x 134 mm. Sea chests stay with an ROV or a diver. "
        "Cleaning is a different head, used on a different day.",
        st["body"],
    ))
    story.append(P(
        "Bay is the ballast machine: four magnetic wheels, a camera, a pencil UT probe, and an "
        "onboard couplant drip. The written envelope is under 300 x 180 x 140 mm and under 6 kg, "
        "through a 450 mm manhole. An earlier layout measured 325 mm long and would not pass as "
        "that envelope. The current layout measures 254 x 160 x 112 mm. Localization counts "
        "stiffener webs, because every bay looks the same. If the tank is not gas-freed, Bay "
        "does not enter.",
        st["body"],
    ))
    story.extend(figure(
        DRAW / "IR-03_bay.png",
        "Figure 2. Bay after the length correction. Measured solid 254 x 160 x 112 mm.",
        st,
    ))

    story.append(P("3.3 Blades and cables: Skin and Sheath", st["h2"]))
    story.append(P(
        "A camera sees erosion and surface cracks. It does not see a spar-cap delamination that "
        "has not opened the skin. Skin is a vacuum crawler used only at stations a drone screen "
        "has already flagged. Six cups, independent vacuum, a wheel probe on the spar and the "
        "web bondline. Sheath is not the default cable tool. A fiber with distributed "
        "temperature sensing is a better thermometer than a robot rediscovering temperature "
        "along an instrumented cable. A cable rider is a closer look, de-energised, and only "
        "in a walkable tunnel or a spare duct. Direct-buried cable gets no robot.",
        st["body"],
    ))

    story.append(P("3.4 Tubes and vessels: Index and Stride", st["h2"]))
    story.append(P(
        "A 19 mm tube is not a crawler problem. Index clamps to the tubesheet, maps the mouths, "
        "feeds a lance, and inserts the NDE probe. A tube is done when the probe data are "
        "interpretable. Stride is the vessel-wall crawler: four magnetic wheels, mechanical "
        "release, visual and UT, through a manway. Adhesion that depends on continuous power "
        "is how climbing robots fall. The measured Stride solid is 426 x 256 x 156 mm. Width and height "
        "sit inside the written 420 x 260 x 180 mm envelope. Length is 6 mm over the written "
        "420 mm and is reported as measured.",
        st["body"],
    ))

    story.append(P("3.5 Flooded conduits: Skid and Dredge", st["h2"]))
    story.append(P(
        "Turbid water makes the camera secondary. Skid surveys: tracks, slight negative or "
        "neutral buoyancy, profiling sonar, camera when visibility allows, UT on steel. Dredge "
        "recovers section: a cutter or brush with force limiting, and a pump. They share portal "
        "gear and they are not the same pass. A machine that grinds shell and then claims a "
        "calibrated UT reading in the same hour is not this design.",
        st["body"],
    ))

    story.append(P("3.6 Rail culverts, concrete boxes, steel boxes", st["h2"]))
    story.append(P(
        "Cess is a short-possession rail-culvert crawler. The design requirement is setup time, "
        "not a brochure speed. Cell images a concrete box and hangs stills on a sparse cloud. "
        "Diaphragm is an inchworm for a steel box: two magnet feet and a wheeled body, "
        "mechanical release, pass a 450 mm manhole. The extended layout is 480 mm long so the "
        "fold, measured 331 x 138 x 177 mm, is the access pose.",
        st["body"],
    ))

    story.append(P("3.7 Irrigation, ducts, hospital air, rubble", st["h2"]))
    story.append(P(
        "These four jobs share a sentence and not a chassis. Row is a ground survey of a drip "
        "line; a 16 mm lateral is not an in-pipe machine. Main enters a buried irrigation main "
        "of about 200 mm and up after a surface search has failed. The hydrophone is the leak "
        "sensor. The camera confirms a joint. The pressure tap records the local drop. A sonde "
        "lets the surface crew mark the dig. The measured Main solid is 234 x 106 x 100 mm, "
        "inside the written target of about 300 x 120 x 110 mm. A bore under 200 mm stays with "
        "Elbow. Duct is a hygiene crawler under 200 mm wide and 120 mm tall; the measured solid "
        "is 231 x 168 x 118 mm. Ward samples air on a route and does not declare a ward safe. "
        "Void is a tethered snake for one void a rescuer points at.",
        st["body"],
    ))
    story.extend(figure(
        DRAW / "IR-22_main.png",
        "Figure 3. Main, the buried-irrigation leak tractor. Measured solid 234 x 106 x 100 mm.",
        st,
    ))

    story.append(P("3.8 Chainage, Elbow, and Sump", st["h2"]))
    story.append(P(
        "Chainage is a hardware kit, not a vehicle: sonde, reel, and receiver. Elbow is three "
        "modules for 75 to 100 mm pipe, including a sharp 90 degree bend and a tee choice. "
        "The straight layout measures 266 x 79 x 70 mm. The 88 mm figure on the design is the "
        "contact-circle diameter of the wall-press wheels, not the axis-aligned width. Forty "
        "metres is a tether and sheath problem as much as a motor problem: ten 90 degree elbows "
        "multiply drag by the capstan factor.",
        st["body"],
    ))
    story.append(P(
        "Sump is two machines. Sump-B is an electric dredge for ballast mud after a gas test, "
        "measured 630 x 360 x 262 mm. Sump-C is the hydrocarbon cleaner: tracks and cutter "
        "hydraulic, electrics outside the classified volume. The measured Sump-C solid is "
        "928 x 560 x 356 mm. Width and height pass the written fold for a 600 mm manhole, "
        "under 580 mm wide and under 400 mm high. Length is slightly over the written "
        "700 to 900 mm body target and is reported as measured, not rounded down.",
        st["body"],
    ))

    story.append(P("4. Revision F expansion", st["h1"]))
    story.append(P(
        "Three of the new machines draw tools the survey named but left out: Flood, an "
        "imaging-sonar vehicle for a fully surcharged culvert; Probe, a towed GPR and "
        "impact-echo sled for voids under a dry invert; and Riser, a caged flyer for vertical "
        "ducts above about 400 mm. Seven more cover neighbouring assets that no earlier "
        "machine fits.",
        st["body"],
    ))
    story.append(bullets([
        "IR-23 Flood. Near-neutral sonar vehicle, 410 x 332 x 226 mm.",
        "IR-24 Probe. Towed void sled, 400 x 244 x 140 mm.",
        "IR-25 Riser. Caged quadrotor, 320 mm cage.",
        "IR-26 Shaft. Manhole scanner lowered through a 600 mm cover.",
        "IR-27 Stack. Wall-press climber for isolated flues of 400 to 700 mm.",
        "IR-28 Silo. Pendant hung from a silo roof hatch.",
        "IR-29 Tower. Magnetic weld crawler for wind-turbine towers.",
        "IR-30 Gallery. Tracked crack and seepage crawler for dam galleries.",
        "IR-31 Bore. Camera sonde for well casings of 100 mm and up.",
        "IR-32 Pile. Clamp crawler for round bridge piles of 300 to 500 mm.",
    ], st["body"]))
    story.extend(figure(
        DRAW / "IR-23_flood.png",
        "Figure 4. Flood, the surcharged-culvert sonar vehicle.",
        st,
    ))
    story.append(P(
        "Six field-support layouts, FS-01 to FS-06, cover a portal ramp, an operator console, "
        "a manhole davit, a wash-down tray, the external hydraulic power pack for Sump-C, and "
        "a recovery winch. Three test rigs, TR-01 to TR-03, are an elbow and tee course, an "
        "adhesion rig, and a Chainage bench. The software package inspectkit implements the "
        "design relations, the Chainage particle filter, the record format, a machine planner, "
        "and a safety monitor. Its localization results are simulations. Details are in "
        "Inspection-Robot-Expansion.md, engineering-calculations.pdf, and "
        "operations-and-validation.pdf.",
        st["body"],
    ))

    story.append(P("5. Layout models and drawings", st["h1"]))
    story.append(P(
        "Each named machine is a CadQuery assembly. The solid is exported as STEP and STL. "
        "The sheet is a first-angle A3 layout: front, top, right side, and a pictorial, with "
        "the design data and the notes from the study. DXF carries the same views at 1:1. "
        "FreeCAD documents import each component as its own body, so a body can be opened and "
        "edited. The imported solids are the CadQuery geometry. Changing a dimension in the "
        "Python source and rebuilding overwrites those documents. TechDraw hidden-line views "
        "may finish when the file is opened and recomputed.",
        st["body"],
    ))
    story.append(P(
        "Table 1 lists the measured axis-aligned envelopes of the layout solids on "
        "28 December 2026. These numbers are CAD bounding boxes. They are not weighed masses, "
        "and they are not shop dimensions. Revision F of the sheets, 28 December 2026, "
        "prints the measured solid beside the written target and keeps the full notes.",
        st["body"],
    ))
    story.append(PageBreak())
    story.append(envelope_table(st))
    story.append(Spacer(1, 2 * mm))
    story.append(P(
        "Table 1. Measured layout envelopes. IR sheets are the inspection machines. "
        "FS sheets are field support, TR sheets are test rigs, and MF sheets are the shop machines in Section 6.",
        st["caption"],
    ))

    story.append(P("6. From wrought stock to a finished part", st["h1"]))
    story.append(P(
        "Raw material in this route means wrought stock, not ore. Bearings, motors, cameras, "
        "encoders, tether, music wire, and Kanthal stay bought. The shop machines exist because "
        "a process needs them, and unnecessary processes were left out.",
        st["body"],
    ))
    story.append(bullets([
        "Cutoff saw, MF-01. First cut. Capacity 40 mm bar, 32 mm plate, and a 680 x 420 mm blank. The blade is a bought band.",
        "Bench lathe, MF-02. The only machine tool. It turns, bores, drills from the tailstock, taps, and winds springs on a mandrel. Swing 460 mm, between centres 560 mm, spindle 40 mm. A roughing cut in 6061, 1 mm deep at 0.2 mm per revolution, is about 150 N. The bed is a 280 x 140 mm box so that cut does not move the tool by a useful amount.",
        "Furnace, MF-03, and quench tank, MF-04. One chamber, 700 x 460 x 240 mm, 70 mm firebrick, Tmax 650 C, two K-type thermocouples. The chamber takes the 640 x 400 x 150 mm hull blank and the 210 mm cutter drum. 6061 solution at 530 C for 45 min, quench in under 15 s into water below 27 C, about 170 litres, then age at 177 C for 8 h. Finish-turn mating diameters after age, not before. Music wire, ASTM A228, is stress-relieved at 232 C for 30 min, then the 15 N arm force is checked again.",
        "Spring mandrel, MF-05. Chucks in the lathe. Wire 0.8 mm, mandrel 4 mm.",
        "Calibration and pull stand, MF-06. Ten drum turns against a tape, then a dead pull with the robot powered off.",
        "Press brake, MF-07. Folds up to 3 mm 6061 sheet on an 800 mm bed before heat treatment.",
        "Weld and fixture bench, MF-08. TIG welding of folded panels and frames.",
    ], st["body"]))
    story.extend(figure(
        DRAW / "MF-03_furnace.png",
        "Figure 5. Heat-treatment furnace. The cycles on the sheet are the cycles this route runs.",
        st,
    ))
    story.append(P(
        "The stepwise route, the process list, the machine list, and the named layout "
        "bodies are in papers/manufacturing-route.pdf. "
        "Build order, if these are built rather than only argued: Chainage, Elbow, Section, "
        "Bay or Diaphragm, Index, Sump-B then Sump-C, then Skin, Dredge, and Void. Sheath as "
        "a robot is last. Spend the same effort on whether the corridor can be fiber-instrumented.",
        st["body"],
    ))

    story.append(P("7. Limitations", st["h1"]))
    story.append(bullets([
        "No machine in this study has been built, weighed, or run in a culvert, tank, pipe, blade, or girder for this work.",
        "The drawings are design layouts. They are not manufacturing drawings and they are not for manufacture.",
        "Vendor numbers cited in the survey are vendor specifications or vendor claims. They are not independent trials.",
        "Academic results are cited as published. This paper does not reproduce those experiments.",
        "Layout envelopes are bounding boxes of the CAD solids. Grousers on tracked vehicles sit about 4 mm below the nominal ground plane, and that offset is inside the measured height.",
        "Sump-C length measures 928 mm against a written body target on the order of 700 to 900 mm. The manhole check that still holds is the folded width and height.",
        "Section stowed length measures 651 mm against a written about 650 mm. The difference is the layout solid, not a field measurement.",
        "Heat-treatment times and the 150 N lathe cut are design checks written on the sheets. They have not been confirmed on a built furnace or a built lathe.",
        "FreeCAD documents contain imported solids. A TechDraw view can remain incomplete until the document is opened and recomputed.",
        "Sump-C's bounding-box diagonal exceeds a 600 mm round opening. Rounded corners or a folded pose are needed.",
        "Software localization results come from a synthetic simulation.",
        "This draft has not been peer reviewed.",
    ], st["body"]))

    story.append(P("8. Conclusion", st["h1"]))
    story.append(P(
        "The ten challenges separate cleanly once the surface, the defect, the access opening, "
        "and the atmosphere are written down. The resulting set is a family of machines and one "
        "shared positioning kit, not one robot. The CAD set makes those layouts inspectable and "
        "editable. The next honest step is a build, starting with Chainage and Elbow, and a "
        "measurement that can falsify the envelopes, the tether drag, and the adhesion budget. "
        "Until that measurement exists, the numbers in this paper remain design targets and "
        "layout measurements.",
        st["body"],
    ))

    story.append(P("References", st["h1"]))
    refs = [
        "Inspection-Robot-Challenges.md, design survey compiled 14 December 2026, including the source list in its Section 14. Vendor pages describe vendor products.",
        "Inspection-Robot-Expansion.md, Revision F companion, 28 December 2026.",
        "Rusu and Tatar, Applied Sciences 12(12):6191, 2022, adapting mechanisms for in-pipe robots.",
        "John and Shafeek, IOP Conf. Ser.: Mater. Sci. Eng. 1272:012016, 2022, pipe-robot review.",
        "Roh and Choi, in-pipe steering chapter, Intech.",
        "Pipebots position paper, Intelligent Buried Pipe Infrastructure, 2019.",
        "Whitman, Zevallos, Travers, and Choset, CMU snake deployment, Mexico City, 2017.",
        "Nielsen, McGugan, and Chen, DTU Wind / IOP, 2025, hybrid drone and robotic UT strategy.",
        "COCrIP, IROS 2017, compliant crawler for a sharp bend in a 75 mm pipe.",
        "Kakogawa and colleagues, Actuation Lab AIRo pages, articulated pipe robot.",
        "Vinten CRAB CRS specifications; Spectis CRXS-75/95.",
        "Eddyfi VersaTrax; TSC Subsea ORCA and MagCrawler; Waygate BRIC and BIKE. Vendor pages.",
        "DSI Marine Trekker and ORCA; Seatools ROCM. Vendor and project pages.",
        "KOKS ESOT and ADEX; Gerotto Zone 0 tank-cleaning systems. Vendor pages.",
        "Sandia blade NDI summaries, OSTI.",
        "Civil Connect, Robotic Solutions for Restricted-Access Rail Infrastructure, January 2026.",
        "Journal of Field Robotics, 2026, acoustic-visual fusion in buried pipes, as cited in the survey.",
    ]
    for i, ref in enumerate(refs, 1):
        story.append(P(f"[{i}] {ref}", st["ref"]))

    story.append(Spacer(1, 6 * mm))
    story.append(P(
        "Data and drawings: the layout models, sheets, and this paper are released with the "
        "project archive. Contact: punyamalaiyajain@gmail.com.",
        st["body"],
    ))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title="Inspection robots for confined infrastructure: a design study",
        author="Punya Malaiya Jain",
    )
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(OUT)


if __name__ == "__main__":
    build()
