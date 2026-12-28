"""Field-support equipment and test rigs for the inspection robots.

Design assemblies. Units are millimetres. Frames larger than the saw blank are
bought as cut stock.
"""

from __future__ import annotations

import math

from common import (
    ALLOY,
    BRONZE,
    DARK,
    FRAME,
    LENS,
    REF,
    RUBBER,
    SENSOR,
    STEEL,
    Model,
    box,
    cyl_x,
    cyl_y,
    cyl_z,
    cylinder_between,
    pipe_elbow,
    shell_box,
)
from expansion import ring_x, ring_y, ring_z


def build_ramp() -> Model:
    model = Model(
        "ramp",
        "FS-01",
        "Culvert portal ramp",
        [
            "Bridges the step between the ground and a culvert invert so Section can drive in.",
            "Two hinged leaves fold for transport. Side rails keep the tracks on the deck.",
            "A tether roller at the head keeps the tether off the concrete edge.",
            "Rated for the heaviest tracked crawler in the set.",
        ],
        [
            ("Deck", "1600 x 500 mm"),
            ("Rise", "Up to 400 mm"),
            ("Load", "60 kg"),
            ("Roller", "Tether roller at the head"),
            ("Transport", "Folds in two"),
        ],
    )
    angle = 14.0
    deck = box(1600, 500, 12, 0, 0, 0).rotate((0, 0, 0), (0, 1, 0), -angle).translate((0, 0, 200))
    model.add(deck, "deck", ALLOY, "Ramp deck")
    for side, y in (("l", 250), ("r", -250)):
        rail = box(1600, 12, 50, 0, y, 25).rotate((0, 0, 0), (0, 1, 0), -angle).translate((0, 0, 200))
        model.add(rail, f"rail_{side}", FRAME, "Side rail")
    model.add(cyl_y(14, 520, 0, 0, 200), "hinge", BRONZE, "Fold hinge")
    model.add(cyl_y(30, 200, 760, 0, 430), "roller", RUBBER, "Tether roller")
    model.add(box(40, 240, 20, 760, 0, 400), "roller_mount", STEEL, "Roller mount")
    model.add(box(80, 520, 20, -770, 0, 10), "foot", RUBBER, "Ramp foot")
    return model


def build_console() -> Model:
    model = Model(
        "console",
        "FS-02",
        "Operator console",
        [
            "Rugged case that opens into the operator station at the access point.",
            "Shows video, chainage with its uncertainty, gas readings, and tether tension.",
            "A hard-wired emergency stop cuts robot drive power.",
            "Stores the inspection records and exports them at the end of the survey.",
        ],
        [
            ("Case", "520 x 380 x 200 mm closed"),
            ("Display", "15 inch, daylight readable"),
            ("Controls", "Two joysticks, emergency stop"),
            ("Power", "Battery, 8 h target"),
            ("Data", "Inspection record store"),
        ],
    )
    model.add(shell_box(520, 380, 140, 0, 0, 70, wall=6), "case", DARK, "Console case")
    model.add(box(500, 360, 8, 0, 0, 120), "panel", ALLOY, "Control panel")
    lid = box(520, 20, 360, 0, -200, 320)
    model.add(lid, "lid", DARK, "Console lid")
    model.add(box(340, 6, 220, 0, -187, 330), "screen", LENS, "Display")
    for side, x in (("l", -150), ("r", 150)):
        model.add(cyl_z(30, 12, x, 40, 130), f"base_{side}", FRAME, "Joystick base")
        model.add(cyl_z(8, 60, x, 40, 160), f"stick_{side}", RUBBER, "Joystick")
    model.add(cyl_z(22, 24, 0, 100, 136), "estop", BRONZE, "Emergency stop")
    model.add(box(160, 80, 6, 0, -60, 127), "keys", FRAME, "Keypad")
    model.add(cyl_x(16, 30, 275, 0, 70), "tether_port", BRONZE, "Tether connector")
    model.add(box(200, 120, 80, 0, 0, 50), "battery", DARK, "Battery")
    return model


def build_davit() -> Model:
    model = Model(
        "davit",
        "FS-03",
        "Manhole davit and tripod",
        [
            "Stands over an open manhole and lowers the robot or the Shaft scanner.",
            "Three legs with feet that lock against spread. A winch on one leg pays out the line.",
            "An encoder on the head sheave measures payout for depth.",
            "This is an equipment davit. It is not a person-rated rescue tripod.",
        ],
        [
            ("Height", "2000 mm"),
            ("Footprint", "1600 mm circle"),
            ("Working load", "100 kg"),
            ("Winch", "Manual, with brake"),
            ("Depth", "Sheave encoder"),
        ],
    )
    top = 2000
    for i, ang in enumerate((90, 210, 330)):
        a = math.radians(ang)
        fx, fy = 800 * math.cos(a), 800 * math.sin(a)
        model.add(cylinder_between((fx, fy, 20), (0, 0, top), 25), f"leg_{i}", STEEL, "Tripod leg")
        model.add(box(120, 120, 20, fx, fy, 10), f"foot_{i}", RUBBER, "Tripod foot")
    model.add(cyl_z(60, 100, 0, 0, top), "head", DARK, "Tripod head")
    model.add(cyl_y(60, 30, 0, 0, top - 110), "sheave", BRONZE, "Head sheave")
    model.add(cyl_y(20, 20, 0, 26, top - 110), "encoder", SENSOR, "Payout encoder")
    model.add(box(160, 140, 160, 0, 400, 1000), "winch", FRAME, "Winch body")
    model.add(cyl_x(70, 120, 0, 400, 1000), "drum", ALLOY, "Winch drum")
    model.add(cylinder_between((0, 400, 1080), (0, 60, top - 110), 4), "line_a", RUBBER, "Hoist line")
    model.add(cyl_z(4, 1200, 0, -60, top - 710), "line_b", RUBBER, "Hoist line")
    model.add(ring_x(30, 18, 12, 0, -60, top - 1340), "hook", STEEL, "Hoist hook")
    model.add(ring_z(330, 300, 40, 0, 0, 20), "reference_cover", REF, "Reference manhole opening, 600 mm")
    return model


def build_wash() -> Model:
    model = Model(
        "wash",
        "FS-04",
        "Wash-down tray",
        [
            "The robot is rinsed and disinfected here after it leaves a sewer, sump, or well.",
            "The tray catches the rinse water. A drain valve returns it to the sewer or a waste tank.",
            "A grate holds the robot above the dirty water.",
            "Size takes Section and Gallery.",
        ],
        [
            ("Tray", "1000 x 600 x 150 mm"),
            ("Grate", "Removable"),
            ("Drain", "Valve at one corner"),
            ("Use", "Rinse and disinfect after retrieval"),
            ("Holds", "Robots up to 700 x 400 mm"),
        ],
    )
    model.add(shell_box(1000, 600, 150, 0, 0, 75, wall=6), "tray", STEEL, "Wash tray")
    for i in range(10):
        model.add(box(20, 580, 10, -450 + i * 100, 0, 80), f"grate_{i}", ALLOY, "Grate bar")
    for side, y in (("l", 280), ("r", -280)):
        model.add(box(980, 20, 20, 0, y, 65), f"ledge_{side}", FRAME, "Grate ledge")
    model.add(cyl_x(16, 60, 530, -240, 30), "drain", BRONZE, "Drain valve")
    model.add(cyl_z(12, 300, -470, 270, 300), "spray_post", FRAME, "Spray post")
    model.add(cyl_x(14, 120, -410, 270, 440), "sprayer", DARK, "Spray nozzle")
    return model


def build_power_pack() -> Model:
    model = Model(
        "power_pack",
        "FS-05",
        "External hydraulic power pack",
        [
            "Sits outside the confined space and drives Sump-C through a hydraulic umbilical.",
            "Keeping the motor outside keeps heat and ignition sources out of the space.",
            "A relief valve limits pressure. A cooler keeps the oil in range.",
            "Quick couplings match the hydraulic coupling on Sump-C.",
        ],
        [
            ("Envelope", "900 x 670 x 680 mm"),
            ("Motor", "5.5 kW"),
            ("Pressure", "160 bar working"),
            ("Reservoir", "60 litres"),
            ("Output", "Hydraulic umbilical"),
        ],
    )
    model.add(box(900, 600, 40, 0, 0, 120), "skid", FRAME, "Skid frame")
    for i, (x, y) in enumerate(((-380, -250), (380, -250), (-380, 250), (380, 250))):
        model.add(cyl_y(50, 40, x, y, 50), f"caster_{i}", RUBBER, "Caster")
    model.add(box(600, 450, 260, -100, 0, 270), "tank", STEEL, "Oil reservoir")
    model.add(cyl_x(110, 360, -100, 0, 520), "motor", DARK, "Drive motor")
    model.add(box(140, 140, 140, 160, 0, 520), "pump", BRONZE, "Hydraulic pump")
    model.add(box(60, 400, 400, 380, 0, 340), "cooler", ALLOY, "Oil cooler")
    model.add(box(160, 120, 100, 160, 0, 190), "manifold", BRONZE, "Hydraulic manifold")
    model.add(cyl_x(20, 50, 270, 0, 190), "coupling", BRONZE, "Hydraulic coupling")
    model.add(box(40, 200, 240, 0, 270, 560), "panel", FRAME, "Control panel")
    model.add(cyl_y(30, 16, 0, 298, 600), "gauge", LENS, "Pressure gauge")
    return model


def build_winch() -> Model:
    model = Model(
        "winch",
        "FS-06",
        "Recovery winch",
        [
            "Pulls a stalled robot back out by its tether or a separate recovery line.",
            "A load cell in line shows the pull. The winch stops above the set limit.",
            "A level-wind lays the line evenly so the payout count stays true.",
            "The frame is anchored or weighted before any pull.",
        ],
        [
            ("Pull", "Up to 2 kN"),
            ("Line", "200 m"),
            ("Drum", "300 mm diameter"),
            ("Limit", "In-line load cell"),
            ("Drive", "Geared motor with brake"),
        ],
    )
    model.add(box(700, 500, 20, 0, 0, 10), "base", FRAME, "Winch base")
    for side, y in (("l", 200), ("r", -200)):
        model.add(box(400, 16, 420, 0, y, 230), f"cheek_{side}", STEEL, "Winch cheek")
    model.add(cyl_y(150, 360, 0, 0, 260), "drum", ALLOY, "Winch drum")
    model.add(cyl_y(200, 12, 0, 180, 260), "flange_l", STEEL, "Drum flange")
    model.add(cyl_y(200, 12, 0, -180, 260), "flange_r", STEEL, "Drum flange")
    model.add(cyl_y(70, 160, 0, 290, 260), "motor", DARK, "Drive motor")
    model.add(cyl_y(12, 400, 260, 0, 260), "level", BRONZE, "Level-wind screw")
    model.add(box(40, 40, 60, 260, 0, 260), "guide", DARK, "Line guide")
    model.add(box(60, 40, 40, 320, 0, 260), "cell", SENSOR, "Tether load cell")
    model.add(cyl_y(20, 20, 0, -218, 260), "encoder", SENSOR, "Payout encoder")
    return model


def build_elbow_course() -> Model:
    model = Model(
        "elbow_course",
        "TR-01",
        "Elbow and tee test course",
        [
            "Clear pipe course for proving Elbow before it goes into a real line.",
            "Two 90 degree bends and a tee in 100 mm bore, the same bore as the Elbow layout.",
            "Clear walls let an observer see where a module jams.",
            "Pass criterion: ten runs through each bend and the tee, and a power-off pull-out.",
        ],
        [
            ("Bore", "100 mm"),
            ("Bend radius", "150 mm"),
            ("Features", "Two bends, one tee"),
            ("Wall", "Clear acrylic"),
            ("Pass", "Ten runs each, power-off pull-out"),
        ],
    )
    z = 300
    model.add(box(2000, 1200, 20, 0, 0, 10), "base", FRAME, "Course base")
    model.add(ring_x(58, 50, 800, -500, -300, z), "run_a", LENS, "Clear pipe")
    model.add(pipe_elbow(150, 50, 58, 90).rotate((0, 0, 0), (0, 0, 1), -90).translate((-100, -150, z)), "bend_a", LENS, "Clear bend")
    model.add(ring_y(58, 50, 400, 50, 50, z), "run_b", LENS, "Clear pipe")
    model.add(pipe_elbow(150, 50, 58, 90).rotate((0, 0, 0), (0, 0, 1), 90).translate((200, 250, z)), "bend_b", LENS, "Clear bend")
    model.add(ring_x(58, 50, 600, 500, 400, z), "run_c", LENS, "Clear pipe")
    model.add(ring_y(58, 50, 400, 500, 150, z), "branch", LENS, "Clear tee branch")
    for i, (x, y) in enumerate(((-800, -300), (50, 50), (700, 400), (500, 0))):
        model.add(box(40, 40, 222, x, y, 131), f"stand_{i}", STEEL, "Pipe stand")
    return model


def build_adhesion() -> Model:
    model = Model(
        "adhesion",
        "TR-02",
        "Adhesion test rig",
        [
            "Measures how hard a magnetic wheel or a suction cup holds on a real surface.",
            "The sample plate tilts from flat to vertical to overhead.",
            "Plates are swapped: clean steel, painted steel, rusted steel, and concrete.",
            "A load cell records the pull-off force. The design margin is set from the worst plate.",
        ],
        [
            ("Plate", "400 x 400 mm"),
            ("Tilt", "0 to 180 degrees"),
            ("Samples", "Clean, painted, rusted steel, concrete"),
            ("Measure", "Pull-off load cell, 500 N"),
            ("Output", "Hold force versus surface and angle"),
        ],
    )
    model.add(box(800, 600, 20, 0, 0, 10), "base", FRAME, "Rig base")
    for side, y in (("l", 260), ("r", -260)):
        model.add(box(40, 40, 600, 0, y, 320), f"post_{side}", STEEL, "Rig post")
    model.add(cyl_y(16, 560, 0, 0, 500), "pivot", BRONZE, "Tilt pivot")
    plate = box(400, 400, 10, 0, 0, 0).rotate((0, 0, 0), (0, 1, 0), 30).translate((0, 0, 500))
    model.add(plate, "plate", DARK, "Sample plate")
    model.add(cyl_y(60, 10, 0, 290, 500), "dial", ALLOY, "Angle dial")
    model.add(box(40, 560, 40, 0, 0, 640), "beam", STEEL, "Cross beam")
    model.add(box(40, 40, 60, 0, 0, 590), "cell", SENSOR, "Pull-off load cell")
    model.add(cyl_z(8, 80, 0, 0, 700), "screw", BRONZE, "Pull screw")
    return model


def build_chainage_bench() -> Model:
    model = Model(
        "chainage_bench",
        "TR-03",
        "Chainage test bench",
        [
            "A straight clear pipe with a tape along it, used to check the Chainage estimate.",
            "Joints at known positions give the filter structural events to lock onto.",
            "A wet or sanded section makes the wheels slip on purpose.",
            "The estimate and its uncertainty are compared with the tape at each station.",
        ],
        [
            ("Length", "3000 mm"),
            ("Bore", "200 mm"),
            ("Joints", "Every 1000 mm"),
            ("Reference", "Steel tape along the pipe"),
            ("Slip", "Wet or sanded section"),
        ],
    )
    z = 250
    model.add(box(3200, 500, 20, 0, 0, 10), "base", FRAME, "Bench base")
    for i in range(3):
        model.add(ring_x(108, 100, 990, -1000 + i * 1000, 0, z), f"pipe_{i}", LENS, "Clear pipe")
    for i, x in enumerate((-500, 500)):
        model.add(ring_x(120, 100, 20, x, 0, z), f"joint_{i}", DARK, "Pipe joint")
    for i, x in enumerate((-1300, 0, 1300)):
        model.add(box(60, 240, 122, x, 0, 81), f"saddle_{i}", STEEL, "Pipe saddle")
    model.add(box(3000, 20, 3, 0, 200, 22), "tape", BRONZE, "Reference tape")
    model.add(cyl_y(120, 100, -1500, 0, 140), "reel", ALLOY, "Bench reel")
    model.add(cyl_y(20, 20, -1500, 60, 140), "encoder", SENSOR, "Payout encoder")
    model.add(box(400, 120, 10, 1000, 0, 155), "slip", RUBBER, "Slip insert")
    return model


FIELD_BUILDERS = [
    ("FS-01_ramp", build_ramp),
    ("FS-02_console", build_console),
    ("FS-03_davit", build_davit),
    ("FS-04_wash", build_wash),
    ("FS-05_power_pack", build_power_pack),
    ("FS-06_winch", build_winch),
]

RIG_BUILDERS = [
    ("TR-01_elbow_course", build_elbow_course),
    ("TR-02_adhesion", build_adhesion),
    ("TR-03_chainage_bench", build_chainage_bench),
]

BUILDERS = FIELD_BUILDERS + RIG_BUILDERS
