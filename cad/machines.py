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
            "First cut. Bar, rod, and sheet leave stock on every face the lathe will finish.",
            "Capacity is 40 mm bar, the largest stock in this route.",
            "The blade is a bought band. The wheels, vise, and frame are the machine.",
            "Coolant is not used on these short cuts. Swarf is brushed off, not washed into the ways of the lathe.",
        ],
        [
            ("Capacity", "40 mm bar, 6 mm plate"),
            ("Blade", "Bought band, 10 mm wide"),
            ("Wheels", "180 mm, two"),
            ("Vise", "Screw, fixed jaw on the frame"),
            ("Drive", "0.4 kW, belt"),
        ],
    )
    model.add(box(620, 280, 16, 0, 0, 8), "base", FRAME, "Base")
    model.add(box(16, 240, 280, -250, 0, 156), "column_l", STEEL, "Wheel column")
    model.add(box(16, 240, 280, 250, 0, 156), "column_r", STEEL, "Wheel column")
    # Wheel centres at 200 mm. The lower blade run is at 110 mm, through the bar in the vise.
    model.add(cyl_y(90, 18, -250, 0, 200), "wheel_l", DARK, "Blade wheel")
    model.add(cyl_y(90, 18, 250, 0, 200), "wheel_r", DARK, "Blade wheel")
    model.add(box(500, 2, 10, 0, 0, 290), "blade_top", ALLOY, "Band blade")
    model.add(box(500, 2, 10, 0, 0, 110), "blade_cut", ALLOY, "Band blade, cutting run")
    model.add(box(70, 40, 50, -80, 0, 80), "vise_fixed", STEEL, "Vise fixed jaw")
    model.add(box(20, 40, 50, 10, 0, 80), "vise_moving", STEEL, "Vise moving jaw")
    model.add(cyl_x(8, 70, 50, 0, 80), "vise_screw", BRONZE, "Vise screw")
    model.add(cyl_x(22, 12, 90, 0, 80), "vise_wheel", DARK, "Vise handwheel")
    model.add(cyl_x(40, 70, -250, -90, 70), "motor", DARK, "Drive motor")
    model.add(cyl_y(28, 12, -250, -70, 200), "motor_pulley", BRONZE, "Wheel pulley")
    return model


def build_lathe() -> Model:
    model = Model(
        "lathe",
        "MF-02",
        "Bench lathe",
        [
            "The only machine tool. It turns, bores, drills from the tailstock, taps, and winds the springs on a mandrel.",
            "Work is 6061 bar to 40 mm and steel rod to 8 mm. Swing is 160 mm. Between centres is 350 mm.",
            "A roughing cut in 6061, 1 mm deep at 0.2 mm per rev, is about 150 N. The bed is a box 160 by 90 mm so that cut does not move the tool by a useful amount.",
            "Spindle is 32 mm, front bearing close to the chuck, rear bearing 100 mm behind it. The overhang to the chuck face is about 80 mm.",
            "Rough turn, leave 0.5 mm, heat treat, then finish the diameters that mate: module outside, bearing seats, drum bore.",
        ],
        [
            ("Swing", "160 mm"),
            ("Between centres", "350 mm"),
            ("Spindle", "32 mm, bearings 100 mm apart"),
            ("Bed", "Box 160 × 90 mm, two ways"),
            ("Design cut", "1 mm × 0.2 mm/rev, about 150 N in 6061"),
            ("Speeds", "Belt, 400 to 1600 rpm"),
        ],
    )
    model.add(box(760, 180, 90, 0, 0, 45), "bed", FRAME, "Bed box")
    model.add(box(700, 22, 18, 10, 48, 99), "way_front", STEEL, "Front way")
    model.add(box(700, 22, 18, 10, -48, 99), "way_rear", STEEL, "Rear way")
    model.add(box(80, 160, 40, -300, 0, 20), "foot_l", FRAME, "Headstock foot")
    model.add(box(80, 160, 40, 300, 0, 20), "foot_r", FRAME, "Tailstock foot")
    # Headstock. Centre height 160 mm, so a 40 mm bar clears the ways.
    model.add(box(150, 140, 120, -250, 0, 150), "headstock", STEEL, "Headstock")
    model.add(cyl_x(16, 170, -250, 0, 160), "spindle", ALLOY, "Spindle")
    model.add(cyl_x(26, 16, -190, 0, 160), "bearing_front", BRONZE, "Front bearing")
    model.add(cyl_x(26, 16, -290, 0, 160), "bearing_rear", BRONZE, "Rear bearing")
    model.add(cyl_x(50, 36, -150, 0, 160), "chuck", DARK, "Three-jaw chuck")
    for i, ang in enumerate((90, 210, 330)):
        rad = math.radians(ang)
        model.add(
            box(18, 14, 16, -128, 28 * math.cos(rad), 160 + 28 * math.sin(rad)),
            f"jaw_{i}",
            STEEL,
            "Chuck jaw",
        )
    model.add(cyl_x(36, 14, -330, 0, 160), "spindle_pulley", BRONZE, "Spindle pulley")
    model.add(cyl_x(42, 80, -250, 0, 52), "motor", DARK, "Spindle motor")
    model.add(box(18, 8, 110, -250, 0, 100), "belt", RUBBER, "Drive belt")
    # Carriage.
    model.add(box(130, 160, 22, 20, 0, 119), "saddle", ALLOY, "Saddle")
    model.add(box(70, 18, 70, 20, -88, 80), "apron", STEEL, "Apron")
    model.add(cyl_x(18, 10, 20, -100, 70), "traverse_wheel", DARK, "Traverse handwheel")
    model.add(box(80, 100, 16, 20, 10, 138), "cross_slide", ALLOY, "Cross slide")
    model.add(cyl_y(14, 8, 20, 70, 146), "cross_wheel", DARK, "Cross-slide handwheel")
    model.add(box(36, 36, 28, 20, 0, 160), "tool_post", STEEL, "Tool post")
    model.add(box(70, 8, 8, 55, 0, 160), "tool", BRONZE, "Turning tool")
    # Leadscrew and tailstock.
    model.add(cyl_x(8, 560, 20, -78, 70), "leadscrew", BRONZE, "Leadscrew")
    model.add(box(110, 100, 90, 250, 0, 155), "tailstock", STEEL, "Tailstock")
    model.add(cyl_x(12, 80, 200, 0, 160), "quill", ALLOY, "Tailstock quill")
    model.add(cyl_x(28, 12, 310, 0, 160), "tail_wheel", DARK, "Tailstock handwheel")
    model.add(cyl_x(6, 30, 155, 0, 160), "centre", STEEL, "Tailstock centre")
    return model


def build_furnace() -> Model:
    model = Model(
        "furnace",
        "MF-03",
        "Heat-treatment furnace",
        [
            "One chamber does the three cycles this route actually runs. Door shown open.",
            "6061 solution: 530 °C, 45 min for these sections, then into the quench tank in under 15 s.",
            "6061 age, after the quench: 177 °C, 8 h, then air cool. Finish-turn the mating diameters after this, not before.",
            "Music wire, ASTM A228, after coiling: 232 °C, 30 min, air cool. Check the 15 N arm force after this cycle, because the coil moves.",
            "Two K-type thermocouples. One controls. The second cuts power if the controller fails. Chamber target is within 10 °C.",
            "Walls are 70 mm insulating firebrick inside a steel skin. Elements are Kanthal, in grooves on both side walls.",
        ],
        [
            ("Chamber", "200 × 160 × 140 mm"),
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
    model.add(box(480, 420, 12, 0, 0, 6), "plinth", FRAME, "Plinth")
    model.add(shell_box(460, 400, 340, 0, 0, 182, wall=3), "case", STEEL, "Outer case")
    model.add(box(70, 380, 300, -185, -10, 176), "insul_l", ALLOY, "Firebrick wall")
    model.add(box(70, 380, 300, 185, -10, 176), "insul_r", ALLOY, "Firebrick wall")
    model.add(box(300, 70, 300, 0, -155, 176), "insul_back", ALLOY, "Firebrick back")
    model.add(box(300, 300, 70, 0, -10, 291), "insul_roof", ALLOY, "Firebrick roof")
    model.add(box(300, 300, 40, 0, -10, 76), "hearth", DARK, "Hearth")
    # Elements: coils suggested by short rods in the side grooves.
    for side, x in (("l", -145), ("r", 145)):
        for i in range(6):
            model.add(cyl_y(4, 140, x, -10, 116 + i * 22), f"element_{side}_{i}", BRONZE, "Kanthal element")
    model.add(box(180, 140, 8, 0, -10, 106), "tray", STEEL, "Charge tray")
    model.add(cyl_z(3, 80, 40, -10, 316), "tc_control", SENSOR, "Control thermocouple")
    model.add(cyl_z(3, 80, -40, -10, 316), "tc_cutout", SENSOR, "Cut-out thermocouple")
    # Door swung to the +X side, insulation plug visible.
    door = box(12, 220, 200, 250, 160, 176)
    plug = box(50, 180, 160, 250, 130, 176)
    model.add(door, "door", STEEL, "Door, open")
    model.add(plug, "door_plug", ALLOY, "Door insulation")
    model.add(cyl_z(8, 200, 250, 250, 176), "hinge", BRONZE, "Door hinge")
    # Control cabinet.
    model.add(box(90, 70, 160, 300, -80, 116), "cabinet", FRAME, "Control cabinet")
    model.add(box(50, 4, 28, 300, -44, 156), "pid", LENS, "Temperature controller")
    model.add(cyl_y(8, 8, 300, -42, 106), "switch", DARK, "Mains switch")
    return model


def build_quench() -> Model:
    model = Model(
        "quench",
        "MF-04",
        "Quench tank",
        [
            "Sits at the furnace door. The part leaves 530 °C and is under the water in under 15 s.",
            "Water starts below 27 °C. Eighteen litres is enough that one tray of these parts does not flash the surface.",
            "The paddle breaks the vapour film. A still quench of a hot tray makes a soft skin and a hard core.",
            "Basket is stainless. It goes into the furnace with the parts, so the transfer is the basket, not a pair of tongs hunting for parts.",
            "After the quench the parts are in the W temper. Age them the same day. Do not leave them overnight on the bench.",
        ],
        [
            ("Tank", "400 × 300 × 320 mm, open"),
            ("Charge", "18 litres, water"),
            ("Start temperature", "Below 27 °C"),
            ("Transfer", "Under 15 s from the furnace door"),
            ("Agitation", "Paddle, continuous during the quench"),
            ("Basket", "Stainless, same tray that sat on the hearth"),
        ],
    )
    model.add(shell_box(400, 300, 320, 0, 0, 160, wall=4), "tank", STEEL, "Quench tank")
    model.add(box(392, 292, 4, 0, 0, 280), "waterline", SENSOR, "Water line")
    model.add(box(200, 150, 8, 0, 0, 80), "basket", ALLOY, "Quench basket")
    model.add(box(8, 8, 180, -90, -65, 170), "basket_leg_a", ALLOY, "Basket leg")
    model.add(box(8, 8, 180, 90, 65, 170), "basket_leg_b", ALLOY, "Basket leg")
    model.add(cyl_z(6, 260, 140, 0, 200), "paddle_shaft", STEEL, "Agitator shaft")
    model.add(box(70, 8, 40, 140, 0, 90), "paddle", DARK, "Agitator paddle")
    model.add(cyl_z(22, 40, 140, 0, 350), "paddle_motor", DARK, "Agitator motor")
    model.add(cyl_z(4, 120, -150, 100, 300), "thermometer", BRONZE, "Tank thermometer")
    model.add(box(40, 30, 8, 0, 0, 330), "hook", BRONZE, "Basket hook")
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


BUILDERS = [
    ("MF-01_saw", build_saw),
    ("MF-02_lathe", build_lathe),
    ("MF-03_furnace", build_furnace),
    ("MF-04_quench", build_quench),
    ("MF-05_spring_tool", build_spring_tool),
    ("MF-06_proof", build_proof),
]
