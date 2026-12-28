"""Shop machines for the robot parts. Design assemblies, not shop drawings.

Each machine exists because a process in the route needs it. Temperatures and
times on the sheets are the cycles those processes run.
"""

from __future__ import annotations

import math

from common import (
    ALLOY,
    BRONZE,
    DARK,
    FRAME,
    LENS,
    RUBBER,
    SENSOR,
    STEEL,
    Model,
    box,
    cyl_x,
    cyl_y,
    cyl_z,
    shell_box,
)


def build_saw() -> Model:
    model = Model(
        "saw",
        "MF-01",
        "Cutoff saw",
        [
            "First cut. Bar, rod, and plate leave stock on every face the lathe will finish.",
            "Sized to the measured blanks: 40 mm bar, 32 mm plate, and a 680 x 420 mm plate blank. The earlier 6 mm plate limit could not cut the reel cheeks or the tubesheet coupon.",
            "The blade is a bought band. The wheels, vise, and frame are the machine.",
            "Coolant is not used on these short cuts. Swarf is brushed off, not washed into the ways of the lathe.",
        ],
        [
            ("Capacity", "40 mm bar, 32 mm plate, blank 680 x 420 mm"),
            ("Blade", "Bought band, 16 mm wide"),
            ("Wheels", "280 mm, two"),
            ("Vise", "Screw, fixed jaw on the frame"),
            ("Drive", "0.75 kW, belt"),
        ],
    )
    model.add(box(980, 420, 18, 0, 0, 9), "base", FRAME, "Base")
    model.add(box(18, 360, 420, -400, 0, 228), "column_l", STEEL, "Wheel column")
    model.add(box(18, 360, 420, 400, 0, 228), "column_r", STEEL, "Wheel column")
    # Wheel centres 280 mm. The lower blade run clears a 32 mm plate in the vise.
    model.add(cyl_y(140, 22, -400, 0, 280), "wheel_l", DARK, "Blade wheel")
    model.add(cyl_y(140, 22, 400, 0, 280), "wheel_r", DARK, "Blade wheel")
    model.add(box(800, 2, 16, 0, 0, 420), "blade_top", ALLOY, "Band blade")
    model.add(box(800, 2, 16, 0, 0, 140), "blade_cut", ALLOY, "Band blade, cutting run")
    model.add(box(90, 70, 70, -120, 0, 110), "vise_fixed", STEEL, "Vise fixed jaw")
    model.add(box(24, 70, 70, 40, 0, 110), "vise_moving", STEEL, "Vise moving jaw")
    model.add(cyl_x(10, 90, 80, 0, 110), "vise_screw", BRONZE, "Vise screw")
    model.add(cyl_x(28, 14, 130, 0, 110), "vise_wheel", DARK, "Vise handwheel")
    model.add(cyl_x(50, 90, -400, -140, 90), "motor", DARK, "Drive motor")
    model.add(cyl_y(36, 14, -400, -90, 280), "motor_pulley", BRONZE, "Wheel pulley")
    return model


def build_lathe() -> Model:
    model = Model(
        "lathe",
        "MF-02",
        "Bench lathe",
        [
            "The only machine tool. It turns, bores, drills from the tailstock, taps, and winds the springs on a mandrel.",
            "Swing is 460 mm so the 420 mm Ward base, the 340 mm reel flange, and the 210 mm cutter drum clear the bed. Between centres is 560 mm so the 540 mm mast tube and the 470 mm dredge axle fit.",
            "A roughing cut in 6061, 1 mm deep at 0.2 mm per rev, is about 150 N. The bed is a box 280 by 140 mm so that cut does not move the tool by a useful amount.",
            "Spindle is 40 mm, front bearing close to the chuck, rear bearing 120 mm behind it.",
            "Rough turn, leave 0.5 mm, heat treat, then finish the diameters that mate: module outside, bearing seats, drum bore.",
        ],
        [
            ("Swing", "460 mm"),
            ("Between centres", "560 mm"),
            ("Spindle", "40 mm, bearings 120 mm apart"),
            ("Bed", "Box 280 x 140 mm, two ways"),
            ("Design cut", "1 mm x 0.2 mm/rev, about 150 N in 6061"),
            ("Speeds", "Belt, 200 to 1200 rpm"),
        ],
    )
    model.add(box(1120, 280, 140, 0, 0, 70), "bed", FRAME, "Bed box")
    model.add(box(1000, 28, 22, 10, 70, 151), "way_front", STEEL, "Front way")
    model.add(box(1000, 28, 22, 10, -70, 151), "way_rear", STEEL, "Rear way")
    model.add(box(100, 260, 50, -480, 0, 25), "foot_l", FRAME, "Headstock foot")
    model.add(box(100, 260, 50, 480, 0, 25), "foot_r", FRAME, "Tailstock foot")
    # Centre height 400 mm. Swing 460 mm then clears the bed top at 140 mm.
    # Chuck face at -278 mm and tailstock centre at +282 mm: 560 mm between centres.
    model.add(box(180, 200, 260, -400, 0, 300), "headstock", STEEL, "Headstock")
    model.add(cyl_x(20, 240, -400, 0, 400), "spindle", ALLOY, "Spindle")
    model.add(cyl_x(32, 18, -320, 0, 400), "bearing_front", BRONZE, "Front bearing")
    model.add(cyl_x(32, 18, -440, 0, 400), "bearing_rear", BRONZE, "Rear bearing")
    model.add(cyl_x(70, 44, -300, 0, 400), "chuck", DARK, "Three-jaw chuck")
    for i, ang in enumerate((90, 210, 330)):
        rad = math.radians(ang)
        model.add(
            box(22, 16, 20, -268, 40 * math.cos(rad), 400 + 40 * math.sin(rad)),
            f"jaw_{i}",
            STEEL,
            "Chuck jaw",
        )
    model.add(cyl_x(46, 16, -510, 0, 400), "spindle_pulley", BRONZE, "Spindle pulley")
    model.add(cyl_x(52, 100, -400, 0, 70), "motor", DARK, "Spindle motor")
    model.add(box(22, 10, 260, -400, 0, 220), "belt", RUBBER, "Drive belt")
    model.add(box(160, 240, 28, 20, 0, 176), "saddle", ALLOY, "Saddle")
    model.add(box(80, 22, 90, 20, -130, 120), "apron", STEEL, "Apron")
    model.add(cyl_x(22, 12, 20, -150, 110), "traverse_wheel", DARK, "Traverse handwheel")
    model.add(box(100, 140, 20, 20, 16, 200), "cross_slide", ALLOY, "Cross slide")
    model.add(cyl_y(16, 10, 20, 100, 210), "cross_wheel", DARK, "Cross-slide handwheel")
    model.add(box(70, 60, 160, 20, 50, 290), "tool_riser", STEEL, "Tool-post riser")
    model.add(box(44, 44, 40, 20, 50, 390), "tool_post", STEEL, "Tool post")
    model.add(box(10, 70, 10, 20, 20, 400), "tool", BRONZE, "Turning tool")
    model.add(cyl_x(10, 900, 20, -110, 110), "leadscrew", BRONZE, "Leadscrew")
    model.add(box(140, 160, 220, 420, 0, 300), "tailstock", STEEL, "Tailstock")
    model.add(cyl_x(16, 110, 340, 0, 400), "quill", ALLOY, "Tailstock quill")
    model.add(cyl_x(34, 14, 500, 0, 400), "tail_wheel", DARK, "Tailstock handwheel")
    model.add(cyl_x(8, 40, 282, 0, 400), "centre", STEEL, "Tailstock centre")
    return model


def build_furnace() -> Model:
    model = Model(
        "furnace",
        "MF-03",
        "Heat-treatment furnace",
        [
            "One chamber does the three cycles this route actually runs. Door shown open.",
            "Chamber 700 x 460 x 240 mm. The largest hull blank is 640 x 400 x 150 mm. The cutter drum is 210 mm across the teeth, so the chamber is taller than that hull.",
            "6061 solution: 530 °C, 45 min for these sections, then into the quench tank in under 15 s.",
            "6061 age, after the quench: 177 °C, 8 h, then air cool. Finish-turn the mating diameters after this, not before.",
            "Music wire, ASTM A228, after coiling: 232 °C, 30 min, air cool. Check the 15 N arm force after this cycle, because the coil moves.",
            "Two K-type thermocouples. One controls. The second cuts power if the controller fails. Chamber target is within 10 °C.",
            "Walls are 70 mm insulating firebrick inside a steel skin. Elements are Kanthal, in grooves on both side walls.",
        ],
        [
            ("Chamber", "700 × 460 × 240 mm"),
            ("Wall", "70 mm firebrick"),
            ("Tmax", "650 °C"),
            ("Solution", "530 °C, 45 min"),
            ("Age", "177 °C, 8 h"),
            ("Spring relief", "232 °C, 30 min"),
            ("Quench delay", "Under 15 s, tank at the door"),
        ],
    )
    # Outer skin and insulation. Door faces +Y so the front view looks into the chamber.
    # The plinth sits on z=0. Earlier coordinates floated the whole furnace 84 mm up.
    model.add(box(900, 640, 16, 0, 0, 8), "plinth", FRAME, "Plinth")
    model.add(shell_box(860, 600, 440, 0, 0, 236, wall=3), "case", STEEL, "Outer case")
    model.add(box(70, 560, 400, -385, -10, 226), "insul_l", ALLOY, "Firebrick wall")
    model.add(box(70, 560, 400, 385, -10, 226), "insul_r", ALLOY, "Firebrick wall")
    model.add(box(700, 70, 400, 0, -255, 226), "insul_back", ALLOY, "Firebrick back")
    model.add(box(700, 460, 70, 0, -10, 411), "insul_roof", ALLOY, "Firebrick roof")
    model.add(box(700, 460, 40, 0, -10, 96), "hearth", DARK, "Hearth")
    for side, x in (("l", -340), ("r", 340)):
        for i in range(9):
            model.add(cyl_y(5, 420, x, -10, 140 + i * 24), f"element_{side}_{i}", BRONZE, "Kanthal element")
    model.add(box(660, 420, 10, 0, -10, 126), "tray", STEEL, "Charge tray")
    model.add(cyl_z(3, 90, 80, -10, 436), "tc_control", SENSOR, "Control thermocouple")
    model.add(cyl_z(3, 90, -80, -10, 436), "tc_cutout", SENSOR, "Cut-out thermocouple")
    door = box(14, 480, 280, 470, 250, 226)
    plug = box(50, 420, 230, 470, 210, 226)
    model.add(door, "door", STEEL, "Door, open")
    model.add(plug, "door_plug", ALLOY, "Door insulation")
    model.add(cyl_z(10, 280, 470, 470, 226), "hinge", BRONZE, "Door hinge")
    model.add(box(110, 80, 180, 520, -160, 130), "cabinet", FRAME, "Control cabinet")
    model.add(box(60, 4, 32, 520, -118, 176), "pid", LENS, "Temperature controller")
    model.add(cyl_y(8, 8, 520, -116, 120), "switch", DARK, "Mains switch")
    return model


def build_quench() -> Model:
    model = Model(
        "quench",
        "MF-04",
        "Quench tank",
        [
            "Sits at the furnace door. The part leaves 530 °C and is under the water in under 15 s.",
            "Water starts below 27 °C. The tank holds the furnace basket and the 640 mm hull. About 170 litres. The earlier 18 litre tank could not take that hull.",
            "The paddle breaks the vapour film. A still quench of a hot tray makes a soft skin and a hard core.",
            "Basket is stainless. It goes into the furnace with the parts, so the transfer is the basket, not a pair of tongs hunting for parts.",
            "After the quench the parts are in the W temper. Age them the same day. Do not leave them overnight on the bench.",
        ],
        [
            ("Tank", "820 × 540 × 420 mm, open"),
            ("Charge", "About 170 litres, water"),
            ("Start temperature", "Below 27 °C"),
            ("Transfer", "Under 15 s from the furnace door"),
            ("Agitation", "Paddle, continuous during the quench"),
            ("Basket", "Stainless, same tray that sat on the hearth"),
        ],
    )
    model.add(shell_box(820, 540, 420, 0, 0, 210, wall=4), "tank", STEEL, "Quench tank")
    model.add(box(812, 532, 4, 0, 0, 370), "waterline", SENSOR, "Water line")
    model.add(box(680, 440, 10, 0, 0, 90), "basket", ALLOY, "Quench basket")
    model.add(box(10, 10, 240, -300, -190, 210), "basket_leg_a", ALLOY, "Basket leg")
    model.add(box(10, 10, 240, 300, 190, 210), "basket_leg_b", ALLOY, "Basket leg")
    model.add(cyl_z(8, 340, 300, 0, 250), "paddle_shaft", STEEL, "Agitator shaft")
    model.add(box(90, 10, 50, 300, 0, 120), "paddle", DARK, "Agitator paddle")
    model.add(cyl_z(26, 46, 300, 0, 450), "paddle_motor", DARK, "Agitator motor")
    model.add(cyl_z(4, 140, -340, 180, 390), "thermometer", BRONZE, "Tank thermometer")
    model.add(box(50, 36, 10, 0, 0, 430), "hook", BRONZE, "Basket hook")
    return model


def build_spring_tool() -> Model:
    model = Model(
        "spring_tool",
        "MF-05",
        "Spring mandrel and guide",
        [
            "Chucks in the lathe. The lathe supplies the turns. This tool supplies the mandrel, the wire tension, and the pitch.",
            "Wire is 0.8 mm music wire. Mandrel is 4 mm. The leg of the coil is the arm, so the coil is short: a few turns, not a compression spring.",
            "Tension pad keeps the wire from climbing the mandrel. Pitch screw advances the guide one wire diameter per turn.",
            "Stress-relieve at 232 °C for 30 min before the arm force is trusted. Music wire closes slightly in that cycle.",
        ],
        [
            ("Wire", "0.8 mm, ASTM A228"),
            ("Mandrel", "4 mm"),
            ("Pitch", "One wire diameter per turn"),
            ("Tension", "Pad, adjustable by the thumb screw"),
            ("After coiling", "232 °C, 30 min, then the 15 N check"),
        ],
    )
    model.add(box(180, 80, 12, 0, 0, 6), "base", FRAME, "Tool base")
    model.add(box(40, 50, 50, -50, 0, 37), "head", STEEL, "Mandrel head")
    model.add(cyl_x(12, 40, -80, 0, 40), "shank", ALLOY, "Lathe shank")
    model.add(cyl_x(2, 50, -20, 0, 40), "mandrel", STEEL, "Mandrel")
    model.add(cyl_y(28, 16, 40, 0, 50), "spool", DARK, "Wire spool")
    model.add(cyl_y(6, 20, 40, 0, 50), "spool_pin", BRONZE, "Spool pin")
    model.add(box(16, 12, 20, 10, 0, 40), "tension_pad", RUBBER, "Tension pad")
    model.add(cyl_z(4, 16, 10, 0, 56), "thumb", BRONZE, "Tension screw")
    model.add(cyl_x(4, 70, 20, 28, 28), "pitch_screw", BRONZE, "Pitch screw")
    model.add(box(10, 8, 16, 8, 28, 36), "guide", STEEL, "Wire guide")
    return model


def build_proof() -> Model:
    model = Model(
        "proof",
        "MF-06",
        "Calibration and pull stand",
        [
            "Two checks, one stand. Length first, then the dead pull.",
            "The reel drum is turned against the tape. Ten turns. The encoder count becomes millimetres.",
            "Weights hang on the load cell. Tension versus count is the stretch correction.",
            "For the pull, the robot is powered off and hooked to the scale. It must come out of the elbow and the gears must still turn.",
            "The scale reads to 250 N. A peak above the tether break strength rejects the build.",
        ],
        [
            ("Tape", "Steel tape, 2 m"),
            ("Scale", "250 N, peak hold"),
            ("Weights", "1, 2, 5, 10 N"),
            ("Length check", "Ten drum turns against the tape"),
            ("Pull", "Power off, record the peak"),
        ],
    )
    model.add(box(520, 180, 16, 0, 0, 8), "base", FRAME, "Stand base")
    model.add(box(16, 16, 280, -220, 0, 156), "post", STEEL, "Scale post")
    model.add(box(80, 16, 16, -180, 0, 290), "arm", STEEL, "Scale arm")
    model.add(box(36, 24, 70, -140, 0, 240), "scale", SENSOR, "Spring scale")
    model.add(cyl_z(3, 40, -140, 0, 190), "hook", BRONZE, "Scale hook")
    model.add(box(90, 70, 40, -140, 0, 40), "clamp", DARK, "Robot clamp")
    model.add(cyl_y(40, 30, 40, 0, 56), "drum_fixture", ALLOY, "Drum fixture")
    model.add(box(8, 8, 60, 40, 0, 40), "drum_post", STEEL, "Drum post")
    model.add(box(160, 8, 2, 140, 40, 18), "tape", BRONZE, "Reference tape")
    model.add(cyl_z(12, 16, 180, -40, 24), "weight_a", DARK, "Calibration weight")
    model.add(cyl_z(16, 20, 210, -40, 26), "weight_b", DARK, "Calibration weight")
    model.add(cyl_z(20, 24, 245, -40, 28), "weight_c", DARK, "Calibration weight")
    return model


def build_brake() -> Model:
    model = Model(
        "brake",
        "MF-07",
        "Sheet press brake",
        [
            "Folds the sheet blanks of hulls, lids, and guards. The lathe cannot form a box.",
            "Bed length 800 mm takes the 680 mm saw blank. Rated for 3 mm 6061 sheet.",
            "Bend 6061 in the soft temper, before solution treatment and age, or it cracks at the bend.",
            "Inside bend radius is at least two sheet thicknesses.",
        ],
        [
            ("Bed length", "800 mm"),
            ("Capacity", "3 mm 6061 sheet"),
            ("Force", "About 150 kN, two hydraulic rams"),
            ("Die", "V-die, 8 times sheet thickness"),
            ("Sequence", "Bend soft, then heat treat"),
        ],
    )
    model.add(box(1000, 500, 20, 0, 0, 10), "base", FRAME, "Base")
    for side, x in (("l", -460), ("r", 460)):
        model.add(box(40, 360, 1100, x, 0, 570), f"upright_{side}", STEEL, "Side frame")
    model.add(box(960, 200, 120, 0, 0, 1060), "crown", STEEL, "Crown beam")
    model.add(box(880, 120, 500, 0, 0, 270), "bed", FRAME, "Lower beam")
    model.add(box(800, 60, 40, 0, 0, 540), "die", DARK, "V-die")
    model.add(box(860, 80, 160, 0, 0, 760), "ram", ALLOY, "Ram")
    model.add(box(800, 20, 80, 0, 0, 640), "punch", DARK, "Punch")
    for side, x in (("l", -300), ("r", 300)):
        model.add(cyl_z(40, 160, x, 0, 920), f"cyl_{side}", BRONZE, "Hydraulic ram")
    model.add(box(700, 20, 20, 0, -120, 570), "backgauge", BRONZE, "Back gauge")
    model.add(box(160, 120, 300, 0, -200, 170), "power", DARK, "Hydraulic power unit")
    return model


def build_weld() -> Model:
    model = Model(
        "weld",
        "MF-08",
        "Weld and fixture bench",
        [
            "Joins folded hull panels and frame members. TIG for aluminium and stainless.",
            "A flat steel table with a grid of fixture holes holds the parts square while they are tacked.",
            "Weld 6061 before the final heat treatment where the part fits the furnace, so the joint regains strength.",
            "Fume extraction and a screen are part of the bench.",
        ],
        [
            ("Table", "1200 x 800 mm, 20 mm steel"),
            ("Process", "TIG, AC for aluminium"),
            ("Fixtures", "Toggle clamps on a hole grid"),
            ("Extraction", "Hood over the table"),
            ("Gas", "Argon cylinder on the frame"),
        ],
    )
    model.add(box(1200, 800, 20, 0, 0, 850), "table", STEEL, "Fixture table")
    for i, (x, y) in enumerate(((-550, -350), (550, -350), (-550, 350), (550, 350))):
        model.add(box(50, 50, 840, x, y, 420), f"leg_{i}", FRAME, "Table leg")
    model.add(box(1100, 700, 12, 0, 0, 200), "shelf", FRAME, "Lower shelf")
    model.add(box(400, 300, 300, -250, 0, 356), "welder", DARK, "TIG welder")
    model.add(cyl_z(110, 1200, 740, -250, 600), "argon", ALLOY, "Argon cylinder")
    model.add(box(1200, 12, 600, 0, -394, 1160), "screen", DARK, "Weld screen")
    model.add(box(600, 400, 120, 0, -180, 1520), "hood", ALLOY, "Fume hood")
    model.add(box(40, 40, 120, 0, -394, 1460), "hood_post", FRAME, "Hood post")
    for i, x in enumerate((-300, 300)):
        model.add(box(40, 80, 40, x, 100, 880), f"clamp_{i}", BRONZE, "Toggle clamp")
    model.add(cyl_x(10, 160, 100, 250, 870), "torch", BRONZE, "TIG torch")
    return model


BUILDERS = [
    ("MF-01_saw", build_saw),
    ("MF-02_lathe", build_lathe),
    ("MF-03_furnace", build_furnace),
    ("MF-04_quench", build_quench),
    ("MF-05_spring_tool", build_spring_tool),
    ("MF-06_proof", build_proof),
    ("MF-07_brake", build_brake),
    ("MF-08_weld", build_weld),
]
