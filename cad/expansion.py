"""Second set of inspection machines, described in Inspection-Robot-Expansion.md.

Design assemblies. Units are millimetres. Made bodies stay inside the shop
capacities of MF-01 to MF-04.
"""

from __future__ import annotations

import math

import cadquery as cq

from common import (
    ALLOY,
    BRONZE,
    DARK,
    FRAME,
    LENS,
    MAGNET,
    REF,
    RUBBER,
    SENSOR,
    STEEL,
    Model,
    box,
    camera,
    cyl_x,
    cyl_y,
    cyl_z,
    cylinder_between,
)
from robots import _hull, _mag_crawler, _track_vehicle


def ring_z(r_out, r_in, h, x, y, z):
    return cyl_z(r_out, h, x, y, z).cut(cyl_z(r_in, h + 2, x, y, z))


def ring_x(r_out, r_in, h, x, y, z):
    return cyl_x(r_out, h, x, y, z).cut(cyl_x(r_in, h + 2, x, y, z))


def ring_y(r_out, r_in, h, x, y, z):
    return cyl_y(r_out, h, x, y, z).cut(cyl_y(r_in, h + 2, x, y, z))


def add_camera(model: Model, x, y, z, scale=0.8, forward="x", tag="cam", desc="Camera"):
    body, lens = camera(x, y, z, scale, forward)
    model.add(body, tag, DARK, desc)
    model.add(lens, f"{tag}_lens", LENS, "Camera lens")


def build_flood() -> Model:
    model = Model(
        "flood",
        "IR-23",
        "Flood surcharged-culvert sonar vehicle",
        [
            "Second payload for Section when the culvert is full and has no air gap.",
            "Near-neutral buoyancy. Four thrusters hold station against a slow current.",
            "Imaging sonar is the eye. The camera is used only when the water clears.",
            "Neutral tether carries power and video and is the retrieval line.",
            "Current limit in the procedure is 0.3 m/s. Above that, wait for the flow to fall.",
        ],
        [
            ("Envelope", "410 × 332 × 226 mm"),
            ("Mass target", "8 to 12 kg in air"),
            ("Access", "450 mm culvert"),
            ("Sensors", "Imaging sonar, camera, depth, IMU"),
            ("Depth rating", "30 m"),
        ],
    )
    model.add(cyl_x(60, 300, 0, 0, 110), "hull", ALLOY, "Pressure tube")
    model.add(cyl_x(64, 16, 158, 0, 110), "cap_f", DARK, "End cap")
    model.add(cyl_x(64, 16, -158, 0, 110), "cap_r", DARK, "End cap")
    model.add(box(320, 220, 40, 0, 0, 190), "foam", ALLOY, "Buoyancy foam")
    for side, y in (("l", 110), ("r", -110)):
        model.add(box(360, 12, 150, 0, y, 105), f"frame_{side}", FRAME, "Side frame")
        model.add(box(380, 24, 16, 0, y, 22), f"skid_{side}", RUBBER, "Landing skid")
    for tag, x, y in (("fl", 120, 136), ("fr", 120, -136), ("rl", -120, 136), ("rr", -120, -136)):
        model.add(ring_x(30, 24, 60, x, y, 90), f"duct_{tag}", DARK, "Thruster duct")
        model.add(cyl_x(14, 40, x, y, 90), f"thr_{tag}", BRONZE, "Thruster")
    model.add(ring_z(28, 22, 40, -40, 0, 220), "duct_v", DARK, "Thruster duct")
    model.add(cyl_z(12, 30, -40, 0, 220), "thr_v", BRONZE, "Thruster")
    model.add(cyl_x(42, 50, 190, 0, 110), "sonar", SENSOR, "Imaging sonar")
    add_camera(model, 170, 0, 175, 0.6, "x", "cam", "Water camera")
    model.add(cyl_x(12, 30, -180, 0, 110), "gland", BRONZE, "Tether gland")
    model.add(cyl_z(10, 14, 60, 0, 44), "depth", SENSOR, "Depth sensor")
    return model


def build_probe() -> Model:
    model = Model(
        "probe",
        "IR-24",
        "Probe dry-invert void sled",
        [
            "Towed behind Section on a second pass over joints the camera flagged.",
            "The GPR antenna rides on skids a few millimetres above a dry invert.",
            "An impact-echo solenoid confirms a suspected void at a stopped station.",
            "Standing water cancels the void call. The procedure refuses it.",
            "Position comes from Section's chainage minus the fixed tow offset.",
        ],
        [
            ("Envelope", "400 × 244 × 140 mm"),
            ("Mass target", "under 6 kg"),
            ("Sensors", "GPR antenna, impact-echo solenoid"),
            ("Tow offset", "Fixed drawbar, recorded with the survey"),
            ("Condition", "Dry invert only"),
        ],
    )
    for side, y in (("l", 110), ("r", -110)):
        model.add(box(300, 24, 14, 0, y, 7), f"runner_{side}", RUBBER, "Sled runner")
        model.add(box(280, 10, 50, 0, y, 39), f"rail_{side}", FRAME, "Sled rail")
    model.add(box(220, 180, 60, -10, 0, 50), "gpr", SENSOR, "GPR antenna")
    model.add(box(240, 230, 10, -10, 0, 85), "deck", ALLOY, "Sled deck")
    model.add(cyl_z(18, 50, 70, 0, 115), "echo", BRONZE, "Impact-echo solenoid")
    model.add(cyl_z(6, 80, 70, 0, 50), "striker", STEEL, "Striker rod")
    model.add(box(60, 50, 30, -80, 0, 105), "logger", DARK, "Data logger")
    model.add(cylinder_between((110, 0, 60), (230, 0, 90), 8), "drawbar", STEEL, "Drawbar")
    model.add(ring_z(14, 7, 12, 236, 0, 90), "hitch", BRONZE, "Tow hitch")
    return model


def build_riser() -> Model:
    model = Model(
        "riser",
        "IR-25",
        "Riser caged duct flyer",
        [
            "Second tool for Duct. Used only in vertical risers larger than about 400 mm.",
            "A light cage lets the flyer touch the wall without striking a rotor.",
            "Downwash stirs dust, so the survey is visual and thermal, not a particle count.",
            "A thin safety line is paid out from the access hatch.",
            "Thermal leak finding needs a real temperature difference.",
        ],
        [
            ("Cage diameter", "320 mm"),
            ("Mass target", "under 1.2 kg"),
            ("Access", "Vertical riser above 400 mm"),
            ("Sensors", "Camera, thermal camera, 2D lidar"),
            ("Endurance target", "8 min"),
        ],
    )
    cz = 160
    model.add(box(90, 90, 30, 0, 0, cz), "core", FRAME, "Flight core")
    for i, ang in enumerate((45, 135, 225, 315)):
        a = math.radians(ang)
        x, y = 95 * math.cos(a), 95 * math.sin(a)
        model.add(cylinder_between((0, 0, cz), (x, y, cz), 6), f"arm_{i}", ALLOY, "Rotor arm")
        model.add(cyl_z(12, 20, x, y, cz + 10), f"motor_{i}", DARK, "Rotor motor")
        model.add(cyl_z(48, 3, x, y, cz + 24), f"rotor_{i}", RUBBER, "Rotor disc")
    model.add(ring_z(160, 154, 6, 0, 0, cz), "hoop_eq", ALLOY, "Cage hoop")
    model.add(ring_x(160, 154, 6, 0, 0, cz), "hoop_a", ALLOY, "Cage hoop")
    model.add(ring_y(160, 154, 6, 0, 0, cz), "hoop_b", ALLOY, "Cage hoop")
    for i, ang in enumerate((0, 90, 180, 270)):
        a = math.radians(ang)
        model.add(
            cylinder_between((40 * math.cos(a), 40 * math.sin(a), cz), (156 * math.cos(a), 156 * math.sin(a), cz), 3),
            f"spoke_{i}",
            ALLOY,
            "Cage spoke",
        )
    add_camera(model, 55, 0, cz - 5, 0.55, "x", "cam", "Camera")
    model.add(cyl_x(9, 16, 52, 0, cz - 28), "thermal", SENSOR, "Thermal lens")
    model.add(cyl_z(22, 16, 0, 0, cz + 24), "lidar", SENSOR, "2D lidar")
    model.add(box(50, 30, 20, 0, 0, cz - 26), "battery", DARK, "Battery")
    return model


def build_shaft() -> Model:
    model = Model(
        "shaft",
        "IR-26",
        "Shaft manhole scanner",
        [
            "Lowered from a tripod through a 600 mm manhole cover. No person enters.",
            "A rotating lidar and camera ring builds the shaft wall as the unit descends.",
            "Depth is cable payout. Rotation is the encoder on the scan ring.",
            "Gas sensors at the bottom of the unit read the benching before the scan starts.",
            "Output feeds MACP or EN 13508-2 manhole coding.",
        ],
        [
            ("Envelope", "300 × 300 × 468 mm"),
            ("Mass target", "6 to 9 kg"),
            ("Access", "600 mm cover"),
            ("Sensors", "Rotating lidar, four cameras, gas module"),
            ("Descent", "Cable payout from the tripod"),
        ],
    )
    model.add(cyl_z(70, 260, 0, 0, 280), "body", ALLOY, "Scanner body")
    model.add(ring_z(140, 128, 12, 0, 0, 300), "scan_ring", DARK, "Scan ring")
    for i, ang in enumerate((0, 90, 180, 270)):
        a = math.radians(ang)
        cx, cy = 112 * math.cos(a), 112 * math.sin(a)
        model.add(cylinder_between((0, 0, 300), (cx, cy, 300), 6), f"spoke_{i}", STEEL, "Ring spoke")
        model.add(box(28, 28, 28, cx, cy, 322), f"cam_{i}", DARK, "Camera")
        model.add(cyl_z(6, 8, cx, cy, 340), f"lamp_{i}", LENS, "Lamp")
    model.add(cyl_z(40, 30, 0, 0, 425), "lidar", SENSOR, "Mapping LiDAR")
    model.add(ring_z(150, 140, 10, 0, 0, 160), "guard_lo", FRAME, "Bumper ring")
    model.add(ring_z(150, 140, 10, 0, 0, 400), "guard_hi", FRAME, "Bumper ring")
    for i, ang in enumerate((45, 135, 225, 315)):
        a = math.radians(ang)
        x, y = 145 * math.cos(a), 145 * math.sin(a)
        model.add(cyl_z(5, 250, x, y, 280), f"bar_{i}", FRAME, "Guard bar")
        model.add(cylinder_between((0, 0, 160), (x, y, 160), 5), f"stay_{i}", FRAME, "Guard stay")
    model.add(cyl_z(40, 60, 0, 0, 120), "gas", SENSOR, "Gas module")
    model.add(cyl_z(20, 30, 0, 0, 75), "down_cam", LENS, "Downward camera")
    model.add(cyl_z(10, 60, 0, 0, 470), "hanger", BRONZE, "Cable hanger")
    model.add(ring_y(18, 10, 10, 0, 0, 510), "eye", STEEL, "Lifting eye")
    return model


def build_stack() -> Model:
    model = Model(
        "stack",
        "IR-27",
        "Stack flue climber",
        [
            "Wall-press climber for cold, isolated chimneys and flues of 400 to 700 mm.",
            "Three actuated arms at 120 degrees press drive wheels into the lining.",
            "Enters only after the flue is isolated, cooled, and gas-tested.",
            "A safety line from the top takes the weight if an arm loses contact.",
            "The lining camera and a laser ring record cracks and section loss.",
        ],
        [
            ("Bore range", "400 to 700 mm"),
            ("Shown bore", "560 mm"),
            ("Mass target", "8 to 12 kg"),
            ("Sensors", "Lining camera, laser ring, gas module"),
            ("Safety", "Top safety line"),
        ],
    )
    model.add(cyl_z(55, 420, 0, 0, 300), "spine", ALLOY, "Climber spine")
    for level, z in (("lo", 160), ("hi", 440)):
        model.add(ring_z(70, 56, 30, 0, 0, z), f"collar_{level}", DARK, "Arm collar")
        for i, ang in enumerate((0, 120, 240)):
            a = math.radians(ang)
            c, s = math.cos(a), math.sin(a)
            model.add(cylinder_between((70 * c, 70 * s, z), (230 * c, 230 * s, z + 40), 9), f"arm_{level}_{i}", STEEL, "Press arm")
            model.add(cylinder_between((70 * c, 70 * s, z + 70), (160 * c, 160 * s, z + 22), 7), f"act_{level}_{i}", BRONZE, "Arm actuator")
            wheel = cyl_y(36, 26, 0, 0, 0).rotate((0, 0, 0), (0, 0, 1), ang).translate((244 * c, 244 * s, z + 40))
            model.add(wheel, f"wheel_{level}_{i}", RUBBER, "Drive wheel")
    model.add(ring_z(80, 56, 16, 0, 0, 300), "laser", SENSOR, "Laser ring")
    model.add(cyl_z(40, 40, 0, 0, 530), "head", DARK, "Camera head")
    model.add(cyl_x(10, 14, 44, 0, 530), "lens", LENS, "Camera lens")
    model.add(box(50, 40, 30, 0, 0, 70), "gas", SENSOR, "Gas module")
    model.add(ring_y(16, 9, 10, 0, 0, 566), "eye", STEEL, "Lifting eye")
    return model


def build_silo() -> Model:
    model = Model(
        "silo",
        "IR-28",
        "Silo roof-hatch pendant",
        [
            "Hangs from the roof hatch of an emptied grain or cement silo.",
            "A pan-tilt head and a lidar inspect the wall and the hopper from the centreline.",
            "Dust is an explosion hazard. The silo is emptied, ventilated, and the pendant is dust-rated.",
            "The pendant never stands on stored material. Bridged grain can collapse.",
            "Height is cable payout from the hatch winch.",
        ],
        [
            ("Envelope", "260 × 260 × 407 mm"),
            ("Mass target", "under 7 kg"),
            ("Access", "Roof hatch 400 mm and up"),
            ("Sensors", "Lidar, pan-tilt camera, dust and gas sensor"),
            ("Rating path", "Dust-ignition protection"),
        ],
    )
    model.add(cyl_z(90, 160, 0, 0, 260), "body", ALLOY, "Pendant body")
    model.add(cyl_z(96, 14, 0, 0, 347), "top", DARK, "End cap")
    model.add(cyl_z(12, 50, 0, 0, 379), "hanger", BRONZE, "Cable hanger")
    model.add(ring_y(18, 10, 10, 0, 0, 414), "eye", STEEL, "Lifting eye")
    model.add(cyl_z(50, 20, 0, 0, 170), "pan", BRONZE, "Pan bearing")
    model.add(box(120, 20, 80, 0, 60, 120), "yoke_l", FRAME, "Tilt yoke")
    model.add(box(120, 20, 80, 0, -60, 120), "yoke_r", FRAME, "Tilt yoke")
    model.add(box(120, 140, 14, 0, 0, 153), "yoke_top", FRAME, "Tilt yoke")
    model.add(cyl_y(40, 96, 0, 0, 100), "head", DARK, "Tilt head")
    model.add(cyl_x(14, 16, 44, 0, 100), "lens", LENS, "Camera lens")
    model.add(cyl_z(36, 30, 0, 0, 40), "lidar", SENSOR, "Mapping LiDAR")
    model.add(box(30, 20, 30, 100, 0, 260), "dust", SENSOR, "Dust and gas sensor")
    model.add(ring_z(130, 122, 10, 0, 0, 260), "bumper", FRAME, "Bumper ring")
    for i, ang in enumerate((90, 210, 330)):
        a = math.radians(ang)
        model.add(cylinder_between((88 * math.cos(a), 88 * math.sin(a), 260), (124 * math.cos(a), 124 * math.sin(a), 260), 5), f"stay_{i}", FRAME, "Guard stay")
    return model


def build_tower() -> Model:
    model = Model(
        "tower",
        "IR-29",
        "Tower wind-turbine weld crawler",
        [
            "Magnetic crawler for the inside of a steel wind-turbine tower.",
            "Follows circumferential and longitudinal welds with an ACFM or phased-array probe.",
            "A weld-tracking sensor keeps the probe on the seam.",
            "Height is tether payout from the tower door. A safety line is anchored above.",
            "The turbine is stopped and locked out before entry.",
        ],
        [
            ("Envelope", "343 × 228 × 137 mm"),
            ("Mass target", "under 9 kg"),
            ("Adhesion", "Permanent magnets, mechanical release"),
            ("NDT", "ACFM or phased-array UT, camera"),
            ("Guide", "Weld-tracking sensor"),
        ],
    )
    top = _mag_crawler(model, 84, 28, (-120, 120), (-100, 100), (280, 160, 54, 86))
    model.add(box(90, 40, 18, 0, 0, 30), "probe", SENSOR, "Weld probe")
    model.add(box(20, 20, 30, 0, 0, 50), "probe_post", BRONZE, "Probe post")
    model.add(box(30, 60, 14, 150, 0, 40), "tracker", SENSOR, "Weld tracker")
    add_camera(model, 160, 0, 100, 0.7, "x", "cam", "Camera")
    model.add(box(60, 70, 20, -40, 0, top + 10), "pack", DARK, "Probe electronics")
    model.add(cyl_x(12, 26, -152, 0, 86), "gland", BRONZE, "Tether gland")
    model.add(box(24, 24, 16, -120, 60, top + 8), "release", MAGNET, "Magnet release cam")
    model.add(ring_y(12, 6, 8, 60, 0, top + 12), "eye", STEEL, "Lifting eye")
    return model


def build_gallery() -> Model:
    model = Model(
        "gallery",
        "IR-30",
        "Gallery dam-inspection crawler",
        [
            "Tracked crawler for drainage and inspection galleries inside a dam.",
            "A laser pair on the camera gives a scale for crack width at a known range.",
            "A thermal camera and a moisture probe map seepage along the gallery wall.",
            "The flow weir readings are logged against chainage from the gallery entrance.",
            "Steps and wet floors are why the chassis is tracked with flippers.",
        ],
        [
            ("Envelope", "528 × 347 × 339 mm"),
            ("Mass target", "18 to 25 kg"),
            ("Sensors", "Scaled camera, thermal camera, moisture probe, lidar"),
            ("Power", "Battery, with tether past 150 m"),
            ("Crack scale", "Laser pair at known range"),
        ],
    )
    y = 145
    _track_vehicle(model, length=460, height=120, width=44, y=y, flipper_len=100, flipper_angle=-24)
    _track_vehicle(model, length=460, height=120, width=44, y=-y, flipper_len=100, flipper_angle=-24)
    _hull(model, 340, 200, 76, 0, 0, 116)
    model.add(cyl_z(18, 140, 40, 0, 224), "mast", ALLOY, "Sensor mast")
    model.add(box(80, 70, 50, 40, 0, 310), "head", DARK, "Sensor head")
    add_camera(model, 95, 0, 310, 0.7, "x", "cam", "Inspection camera")
    model.add(cyl_x(4, 14, 88, 24, 300), "laser_l", LENS, "Laser caliper")
    model.add(cyl_x(4, 14, 88, -24, 300), "laser_r", LENS, "Laser caliper")
    model.add(cyl_x(12, 18, 88, 0, 285), "thermal", SENSOR, "Thermal lens")
    model.add(cyl_z(36, 28, -80, 0, 168), "lidar", SENSOR, "Mapping LiDAR")
    model.add(cylinder_between((0, 100, 120), (0, 165, 200), 6), "probe_arm", BRONZE, "Probe arm")
    model.add(cyl_y(10, 20, 0, 170, 200), "moisture", SENSOR, "Moisture probe")
    model.add(box(90, 120, 30, -110, 0, 100), "battery", DARK, "Battery")
    return model


def build_bore() -> Model:
    model = Model(
        "bore",
        "IR-31",
        "Bore well-casing camera sonde",
        [
            "Lowered on a cable into a water well or borehole casing of 100 mm and up.",
            "Spring centralisers hold the sonde on the casing axis.",
            "A down-view camera leads. A rotating side-view camera inspects the casing and screens.",
            "Depth is cable payout at the wellhead sheave.",
            "The sonde is disinfected before and after a drinking-water well.",
        ],
        [
            ("Body", "60 mm diameter × 480 mm"),
            ("Casing", "100 mm and up"),
            ("Mass target", "under 3 kg"),
            ("Sensors", "Down camera, side camera, temperature, conductivity"),
            ("Depth", "Cable payout"),
        ],
    )
    model.add(cyl_z(30, 400, 0, 0, 260), "body", ALLOY, "Sonde body")
    model.add(cyl_z(26, 40, 0, 0, 40), "nose", DARK, "Nose housing")
    model.add(cyl_z(10, 8, 0, 0, 16), "down_lens", LENS, "Camera lens")
    model.add(cyl_z(32, 50, 0, 0, 110), "side_head", DARK, "Side-view head")
    model.add(cyl_x(9, 10, 34, 0, 110), "side_lens", LENS, "Camera lens")
    model.add(cyl_x(5, 8, 34, 0, 130), "lamp", LENS, "Lamp")
    for level, z in (("lo", 180), ("hi", 400)):
        model.add(ring_z(36, 30.5, 16, 0, 0, z), f"collar_{level}", BRONZE, "Centraliser collar")
        for i, ang in enumerate((0, 120, 240)):
            a = math.radians(ang)
            c, s = math.cos(a), math.sin(a)
            model.add(cylinder_between((34 * c, 34 * s, z - 30), (48 * c, 48 * s, z), 2.5), f"bow_a_{level}_{i}", STEEL, "Centraliser bow")
            model.add(cylinder_between((48 * c, 48 * s, z), (34 * c, 34 * s, z + 30), 2.5), f"bow_b_{level}_{i}", STEEL, "Centraliser bow")
    model.add(box(16, 16, 30, 36, 0, 290), "cond", SENSOR, "Conductivity cell")
    model.add(cyl_z(14, 40, 0, 0, 480), "head", BRONZE, "Cable head")
    return model


def build_pile() -> Model:
    model = Model(
        "pile",
        "IR-32",
        "Pile bridge-pier clamp crawler",
        [
            "Clamps around a round bridge pile and climbs it above and below the waterline.",
            "Two hinged half-rings close around the pile. Rubber rollers drive along it.",
            "A camera and a sonar image the surface. A UT shoe checks steel piles.",
            "The reference pile is shown for fit and is not part of the machine.",
            "Current and debris limit use. Work in slack water.",
        ],
        [
            ("Pile diameter", "300 to 500 mm"),
            ("Shown pile", "400 mm"),
            ("Mass target", "15 to 22 kg"),
            ("Sensors", "Camera, imaging sonar, UT shoe"),
            ("Drive", "Four rubber rollers"),
        ],
    )
    model.add(cyl_z(200, 500, 0, 0, 250), "reference_pile", REF, "Reference pile, 400 mm")
    for level, z in (("lo", 150), ("hi", 350)):
        for half, start in (("a", 0), ("b", 180)):
            ring = (
                cq.Workplane("XZ")
                .moveTo(270, 0)
                .rect(24, 30)
                .revolve(170, (0, 0, 0), (0, 1, 0))
                .rotate((0, 0, 0), (0, 0, 1), start + 5)
                .translate((0, 0, z))
            )
            model.add(ring, f"ring_{level}_{half}", STEEL, "Clamp half-ring")
        model.add(cyl_z(14, 50, 270, 0, z), f"hinge_{level}", BRONZE, "Clamp hinge")
        model.add(box(30, 40, 40, -270, 0, z), f"latch_{level}", DARK, "Clamp latch")
        for i, ang in enumerate((45, 135, 225, 315)):
            a = math.radians(ang)
            c, s = math.cos(a), math.sin(a)
            roller = cyl_y(26, 30, 0, 0, 0).rotate((0, 0, 0), (0, 0, 1), ang).translate((226 * c, 226 * s, z))
            model.add(roller, f"roller_{level}_{i}", RUBBER, "Drive roller")
            model.add(cylinder_between((240 * c, 240 * s, z), (262 * c, 262 * s, z), 8), f"strut_{level}_{i}", ALLOY, "Roller strut")
    for i, ang in enumerate((90, 270)):
        a = math.radians(ang)
        model.add(cyl_z(12, 200, 270 * math.cos(a), 270 * math.sin(a), 250), f"post_{i}", FRAME, "Frame post")
    model.add(box(120, 70, 100, 0, 320, 250), "pod", ALLOY, "Sensor pod")
    model.add(cyl_y(12, 16, -30, 280, 270), "lens", LENS, "Camera lens")
    model.add(cyl_y(24, 20, 30, 278, 230), "sonar", SENSOR, "Imaging sonar")
    model.add(box(30, 20, 30, 0, -320, 250), "ut_pod", DARK, "UT pod")
    model.add(cylinder_between((0, -310, 250), (0, -210, 250), 6), "ut_arm", BRONZE, "UT shoe arm")
    model.add(cyl_y(12, 8, 0, -205, 250), "ut", SENSOR, "UT shoe")
    return model


BUILDERS = [
    ("IR-23_flood", build_flood),
    ("IR-24_probe", build_probe),
    ("IR-25_riser", build_riser),
    ("IR-26_shaft", build_shaft),
    ("IR-27_stack", build_stack),
    ("IR-28_silo", build_silo),
    ("IR-29_tower", build_tower),
    ("IR-30_gallery", build_gallery),
    ("IR-31_bore", build_bore),
    ("IR-32_pile", build_pile),
]
