"""Design assemblies for every machine in Inspection-Robot-Challenges.md.

Parts are the mechanisms in that document: hulls, drives, adhesion, and payloads.
They are design models, not manufacturing models.
"""

from __future__ import annotations

import math

import cadquery as cq

from common import (
    ALLOY,
    BRONZE,
    CUP,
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
    flipper,
    mag_wheel_parts,
    pipe_elbow,
    road_wheels,
    shell_box,
    shell_cyl_z,
    sprocket,
    suction_cup,
    track_belt,
    union_all,
)


def _hull(model: Model, lx, ly, lz, x, y, z, name="hull", desc="Sealed hull", wall=4.0):
    """Open shell plus a lid, so the solid is a hull rather than a billet."""
    model.add(shell_box(lx, ly, lz, x, y, z, wall), name, STEEL, desc)
    top = z + lz / 2.0
    inset = wall + 3.0
    model.add(
        box(max(lx - 2 * inset, 8), max(ly - 2 * inset, 8), 3.0, x, y, top - 1.5),
        f"{name}_lid",
        DARK,
        "Access lid",
    )


def _track_vehicle(
    model: Model,
    *,
    length: float,
    height: float,
    width: float,
    y: float,
    thick: float = 12,
    wheel_n: int = 4,
    flipper_len: float = 0,
    flipper_angle: float = -28,
):
    """One track station: grouser belt, road wheels, sprocket, idler. Returns (end_x, top_z, center_z)."""
    cz = height / 2.0
    belt = track_belt(length, height, width, thick, 0, y, cz)
    end = (length - height) / 2.0
    span = length - height
    shoes = []
    for i in range(6):
        gx = (-0.5 + (i + 0.5) / 6.0) * span
        shoes.append(box(12, width * 0.9, 6, gx, y, -1.0))
        shoes.append(box(12, width * 0.9, 6, gx, y, height + 1.0))
    side = "LH" if y > 0 else "RH"
    model.add(union_all([belt, *shoes]), f"track_{side}", RUBBER, f"Grouser track {side}")
    pitch_r = max(height * 0.22, 8)
    for i, wheel in enumerate(road_wheels(length, height, width, 0, y, cz, wheel_n, pitch_r)):
        model.add(wheel, f"road_{side}_{i}", ALLOY, "Road wheel")
    cavity = max(height / 2.0 - thick - 3.0, 8.0)
    face = width * 0.72
    model.add(sprocket(cavity, face, 8, -end, y, cz), f"sprocket_{side}", DARK, "Drive sprocket")
    model.add(cyl_y(cavity * 0.82, face * 0.85, end, y, cz), f"idler_{side}", ALLOY, "Front idler")
    if y > 0:
        model.add(cyl_y(max(7.0, height * 0.07), y * 2.0 - width, -end, 0, cz), "drive_axle", STEEL, "Drive axle")
    if flipper_len:
        for which, pivot_x, ang in (
            ("front", end, flipper_angle),
            ("rear", -end, 180 - flipper_angle),
        ):
            arm = flipper(flipper_len, width * 0.92, thick, (pivot_x, y, cz), ang)
            model.add(arm, f"flipper_{which}_{side}", DARK, f"Flipper {which}")
    return end, height, cz


def build_section(deployed: bool = True) -> Model:
    pose = "deployed" if deployed else "stowed"
    model = Model(
        f"section_{pose}",
        "IR-01",
        f"Section culvert crawler ({pose})",
        [
            "Tracked flipper chassis for box and round culverts from about 450 mm.",
            "LiDAR above the waterline and a profiling sonar below, on one mast.",
            "Tether payout is the primary chainage. The vehicle is always recoverable.",
            "Stowed envelope 650 × 340 × 200 mm. Mast travel to 1200 mm in this layout.",
            "Shown pose: " + pose + ".",
        ],
        [
            ("Stowed envelope", "650 × 340 × 200 mm"),
            ("Design width", "340 mm"),
            ("Mast", "200 mm stowed / 1200 mm deployed"),
            ("Mass target", "20–30 kg"),
            ("Power", "48 V, fibre tether, 300 m"),
            ("Rating", "IP68, pull-home tether"),
        ],
    )
    length, height, width = 560, 130, 46
    y = 147
    end, top, cz = _track_vehicle(
        model, length=length, height=height, width=width, y=y, flipper_len=120, flipper_angle=-26
    )
    _track_vehicle(
        model, length=length, height=height, width=width, y=-y, flipper_len=120, flipper_angle=-26
    )
    _hull(model, 450, 200, 78, 0, 0, 96)
    model.add(box(70, 160, 28, -170, 0, 142), "gas_pack", SENSOR, "Gas module O2 LEL H2S CO")
    model.add(cyl_x(16, 36, -245, 0, 96), "tether_gland", BRONZE, "Tether gland")
    # Forward and rear cameras stay inside the stowed envelope. The mast camera is the zoom still.
    fwd_body, fwd_lens = camera(248, 0, 108, 0.7, "x")
    model.add(fwd_body, "cam_fwd", DARK, "Forward camera")
    model.add(fwd_lens, "cam_fwd_lens", LENS, "Forward camera lens")
    rear_body, rear_lens = camera(-248, 0, 108, 0.7, "-x")
    model.add(rear_body, "cam_rear", DARK, "Rear camera")
    model.add(rear_lens, "cam_rear_lens", LENS, "Rear camera lens")
    # Deployed mast travel is 1200 mm. Stowed, the head sits inside the 200 mm envelope.
    if deployed:
        head_z = 1150
        model.add(cyl_z(20, 520, 0, 0, 400), "mast_outer", ALLOY, "Mast outer tube")
        model.add(cyl_z(13, 540, 0, 0, 920), "mast_inner", ALLOY, "Mast inner tube")
    else:
        head_z = 132
        model.add(cyl_z(20, 36, 0, 0, 158), "mast_outer", ALLOY, "Mast outer tube")
        model.add(cyl_z(13, 28, 0, 0, 150), "mast_inner", ALLOY, "Mast inner tube")
    model.add(box(90, 70, 46, 8, 0, head_z + 10), "sensor_head", DARK, "Sensor head")
    model.add(cyl_z(28, 22, -20, 0, head_z + 36), "lidar", SENSOR, "Laser profiler")
    body, lens = camera(55, 0, head_z + 12, 0.9, "x")
    model.add(body, "ptz_body", DARK, "Mast camera")
    model.add(lens, "ptz_lens", LENS, "Mast camera lens")
    model.add(cyl_x(22, 48, end + 20, 0, 48), "sonar", SENSOR, "Profiling sonar")
    return model


def build_cess() -> Model:
    model = Model(
        "cess",
        "IR-10",
        "Cess rail-culvert crawler",
        [
            "Sized to rig from the cess inside a short possession.",
            "Sonar for silt depth, camera for the lining, gas sensor on sealed crossings.",
            "Record must carry the asset identifier and chainage from the headwall.",
            "Target setup is the design requirement: about 20 minutes, not a two-hour entry.",
        ],
        [
            ("Envelope", "560 × 300 × 185 mm"),
            ("Mass target", "12–16 kg"),
            ("Power", "Battery under 100 m, tether beyond"),
            ("Sensors", "Camera, sonar, O2, LEL"),
        ],
    )
    y = 127
    _track_vehicle(model, length=420, height=110, width=40, y=y, flipper_len=90, flipper_angle=-22)
    _track_vehicle(model, length=420, height=110, width=40, y=-y, flipper_len=90, flipper_angle=-22)
    _hull(model, 300, 170, 64, 0, 0, 100, desc="Hull and battery bay")
    model.add(box(110, 130, 36, -40, 0, 148), "battery", DARK, "Battery")
    body, lens = camera(168, 0, 108, 0.85, "x")
    model.add(body, "cam", DARK, "Forward camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    model.add(cyl_x(26, 40, 210, 0, 42), "sonar", SENSOR, "Silt sonar")
    model.add(box(48, 70, 28, -120, 0, 145), "gas", SENSOR, "Gas module")
    return model


def build_cell() -> Model:
    model = Model(
        "cell",
        "IR-11",
        "Cell concrete box-girder crawler",
        [
            "Floor vehicle for concrete box cells, including steps between cells.",
            "No magnets. LiDAR map on the first pass, stills hung on that map.",
            "Enters before a person after an incident.",
            "Crack width is scaled only when a target is in the frame.",
        ],
        [
            ("Envelope", "600 × 320 × 230 mm"),
            ("Mass target", "15–25 kg"),
            ("Sensors", "LiDAR, pan-tilt camera"),
            ("Localisation", "Sparse cloud plus chainage"),
        ],
    )
    y = 138
    _track_vehicle(model, length=440, height=120, width=42, y=y, flipper_len=100, flipper_angle=-24)
    _track_vehicle(model, length=440, height=120, width=42, y=-y, flipper_len=100, flipper_angle=-24)
    _hull(model, 320, 180, 70, 0, 0, 112)
    model.add(cyl_z(42, 36, -30, 0, 168), "lidar", SENSOR, "Mapping LiDAR")
    model.add(cyl_z(14, 48, 40, 0, 155), "pan_post", ALLOY, "Camera pan post")
    body, lens = camera(40, 0, 196, 0.8, "x")
    model.add(body, "ptz", DARK, "Pan-tilt camera")
    model.add(lens, "ptz_lens", LENS, "Camera lens")
    return model


def build_skid() -> Model:
    model = Model(
        "skid",
        "IR-08",
        "Skid flooded-conduit survey vehicle",
        [
            "Invert crawler for penstocks and intakes that stay full.",
            "Profiling sonar is the geometry sensor. The camera is secondary in turbidity.",
            "Magnetic track shoes are a steel-penstock option; this layout shows rubber tracks.",
            "Survey current limit in the procedure: 0.5 m/s. The unit is isolated.",
        ],
        [
            ("Envelope", "980 × 540 × 380 mm"),
            ("Mass target", "40–80 kg"),
            ("Tether", "500 m standard drum, fibre and power"),
            ("Sensors", "Profiling sonar, camera, UT arm on steel"),
        ],
    )
    y = 230
    _track_vehicle(model, length=720, height=180, width=70, y=y, thick=16, wheel_n=5, flipper_len=0)
    _track_vehicle(model, length=720, height=180, width=70, y=-y, thick=16, wheel_n=5, flipper_len=0)
    _hull(model, 560, 340, 120, -20, 0, 200, desc="Pressure hull", wall=6)
    model.add(cyl_y(42, 300, -40, 0, 300), "buoy_y", ALLOY, "Buoyancy roller")
    sonar = cyl_x(70, 150, 400, 0, 130).rotate((400, 0, 130), (400, 1, 130), -18)
    model.add(sonar, "sonar", SENSOR, "Profiling sonar head")
    body, lens = camera(250, 0, 250, 1.1, "x")
    model.add(body, "cam", DARK, "Inspection camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    model.add(box(36, 28, 80, 180, 120, 120), "ut_arm", BRONZE, "UT shoe arm")
    model.add(cyl_z(16, 8, 180, 150, 78), "ut_shoe", SENSOR, "UT shoe")
    model.add(cyl_x(22, 40, -320, 0, 200), "gland", BRONZE, "Tether gland")
    return model


def build_dredge() -> Model:
    model = Model(
        "dredge",
        "IR-09",
        "Dredge conduit cleaning vehicle",
        [
            "Separate machine from Skid. Same portal winch, different vehicle.",
            "Cutter or brush breaks shell; a pump moves slurry. The robot does not carry spoil.",
            "Force and torque limits protect lining and coating.",
            "Acceptance is a later Skid survey of recovered section area, at a few metres per hour.",
        ],
        [
            ("Envelope", "1180 × 680 × 520 mm"),
            ("Cleaning rate", "A few m/h in thick shell"),
            ("Discharge", "DN125 slurry flange"),
            ("Deployment", "Shared with Skid, vehicle always pullable"),
        ],
    )
    y = 280
    _track_vehicle(model, length=780, height=200, width=90, y=y, thick=18, wheel_n=5)
    _track_vehicle(model, length=780, height=200, width=90, y=-y, thick=18, wheel_n=5)
    _hull(model, 620, 400, 140, -40, 0, 230, name="deck", desc="Deck hull", wall=8)
    model.add(box(280, 50, 40, 280, 0, 200), "arm", STEEL, "Cutter arm")
    drum = cyl_y(90, 320, 460, 0, 150)
    teeth = []
    for i in range(8):
        ang = i * 45
        tooth = box(18, 28, 22, 460 + 96, 0, 150)
        tooth = tooth.rotate((460, 0, 150), (460, 1, 150), ang)
        teeth.append(tooth)
    model.add(union_all([drum, *teeth]), "cutter", DARK, "Force-limited cutter drum")
    model.add(cyl_x(100, 260, -40, 0, 360), "pump", BRONZE, "Dredge pump")
    model.add(cyl_x(62, 80, -340, 0, 250), "flange", STEEL, "DN125 slurry flange")
    model.add(cyl_z(18, 70, -200, 140, 310), "hose_bend", BRONZE, "Slurry elbow")
    return model


def _mag_crawler(model: Model, wheel_d, wheel_w, xs, ys, chassis):
    lx, ly, lz, zc = chassis
    _hull(model, lx, ly, lz, 0, 0, zc, name="chassis", desc="Chassis", wall=4)
    z_axle = wheel_d / 2.0
    z_floor = zc - lz / 2.0
    for x in xs:
        for y in ys:
            tire, ring, hub = mag_wheel_parts(wheel_d, wheel_w, x, y, z_axle)
            tag = f"{'f' if x > 0 else 'r'}{'l' if y > 0 else 'r'}"
            model.add(tire, f"tire_{tag}", RUBBER, "Magnetic wheel tire")
            model.add(ring, f"magnet_{tag}", MAGNET, "Permanent magnet ring")
            model.add(hub, f"hub_{tag}", ALLOY, "Wheel hub")
            y_face = math.copysign(ly / 2.0, y)
            model.add(
                box(18, abs(y - y_face) + 16, (z_floor - z_axle) + 20, x, (y + y_face) / 2.0, (z_floor + z_axle) / 2.0),
                f"yoke_{tag}",
                DARK,
                "Wheel yoke",
            )
    model.add(cyl_y(z_axle * 0.22, ly + 24, xs[0], 0, z_axle), "axle_rear", STEEL, "Rear axle")
    model.add(cyl_y(z_axle * 0.22, ly + 24, xs[-1], 0, z_axle), "axle_front", STEEL, "Front axle")
    return zc + lz / 2.0


def build_plate() -> Model:
    model = Model(
        "plate",
        "IR-02",
        "Plate hull crawler",
        [
            "Deck-launched shell survey while the ship is afloat.",
            "Permanent magnets. Power loss leaves the vehicle on the plate.",
            "Coating-tolerant thickness (ART or EMAT) and a silver/silver-chloride half-cell.",
            "Depth rating of this layout: 30 m. Niche areas and propellers are out of scope.",
            "Hold target 400 N on a 12 kg vehicle. Minimum bilge radius 1 m.",
        ],
        [
            ("Envelope", "400 × 280 × 160 mm"),
            ("Mass target", "12 kg"),
            ("Hold", "400 N permanent magnet"),
            ("Depth", "30 m"),
            ("NDT", "ART or EMAT lane, CP half-cell, camera"),
        ],
    )
    top = _mag_crawler(model, 90, 32, (-125, 125), (-118, 118), (320, 190, 58, 86))
    body, lens = camera(185, 0, 100, 0.9, "x")
    model.add(body, "cam", DARK, "Forward camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    model.add(box(70, 36, 16, 0, 0, 28), "ut_shoe", SENSOR, "Thickness shoe")
    model.add(cyl_z(8, 22, -40, 48, 30), "half_cell", BRONZE, "CP half-cell")
    model.add(cyl_x(14, 30, -175, 0, 78), "gland", BRONZE, "Tether gland")
    model.add(box(40, 80, 22, -40, 0, top + 8), "probe_pack", DARK, "Probe electronics")
    return model


def build_bay() -> Model:
    model = Model(
        "bay",
        "IR-03",
        "Bay ballast-tank crawler",
        [
            "Through a 450 mm manhole, no inspector in the tank.",
            "Front axle yaws so a 90° step from web to plate is a designed transition.",
            "Localises by counting stiffener webs against the drawing.",
            "Enters only after the tank is gas-freed and monitored.",
            "A flooded-tank general visual survey stays with a mini-ROV.",
        ],
        [
            ("Envelope", "300 × 180 × 140 mm"),
            ("Mass target", "under 6 kg"),
            ("Access", "450 mm manhole"),
            ("NDT", "Pencil UT with onboard water drip, camera"),
        ],
    )
    # Length stays under the written 300 mm envelope. The earlier axle span
    # and camera station measured 325 mm and would not pass as that layout.
    _mag_crawler(model, 72, 24, (-90, 90), (-68, 68), (214, 116, 46, 74))
    model.add(cyl_z(26, 10, 90, 0, 52), "yaw_bearing", BRONZE, "Front axle yaw bearing")
    body, lens = camera(112, 0, 86, 0.62, "x")
    model.add(body, "cam", DARK, "Camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    model.add(cyl_z(8, 20, 12, 0, 34), "ut", SENSOR, "Pencil UT probe")
    model.add(box(32, 24, 16, -28, 0, 104), "couplant", ALLOY, "Couplant reservoir")
    return model


def build_stride() -> Model:
    model = Model(
        "stride",
        "IR-07",
        "Stride vessel-wall crawler",
        [
            "Magnetic wheel platform for vessels and boiler waterwalls.",
            "Two axle rows pass 90° concave and convex corners, including manway lips.",
            "Magnets release by a mechanical shunt. Power off remains attached.",
            "Cleaning water is a separate nozzle bar. The UT pass is dry of that hose.",
            "Deployed through a 300 mm manway. About 8–10 kg.",
        ],
        [
            ("Envelope", "420 × 260 × 180 mm"),
            ("Mass target", "8–10 kg"),
            ("Access", "300 mm manway"),
            ("Payload", "UT wheel or small phased array, camera"),
        ],
    )
    top = _mag_crawler(model, 100, 32, (-155, 155), (-112, 112), (340, 180, 62, 100))
    model.add(box(40, 250, 24, -155, 0, 88), "axle_r", DARK, "Rear axle beam")
    model.add(box(40, 250, 24, 155, 0, 88), "axle_f", DARK, "Front axle beam")
    model.add(cyl_z(26, 10, 155, 0, 70), "swivel", BRONZE, "Axle swivel for a 90° corner")
    model.add(box(110, 60, 30, 0, 0, top + 10), "array", SENSOR, "UT array pad")
    body, lens = camera(200, 0, 110, 0.8, "x")
    model.add(body, "cam", DARK, "Camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    model.add(box(28, 28, 18, -190, 0, 100), "shunt", MAGNET, "Magnet release cam")
    return model


def _foot(x, z_hinge, angle, name_suffix, model: Model, flip=1):
    """Magnet foot. angle 0 sits on the floor; positive folds the plate upward. Release is a quarter-gear."""
    plate = box(120, 100, 18, 60 * flip, 0, -39)
    ear = box(24, 36, 52, 0, 0, -12)
    gear = cyl_y(16, 24, 0, 14, 4)
    part = union_all([plate, ear, gear]).rotate((0, 0, 0), (0, 1, 0), angle).translate((x, 0, z_hinge))
    model.add(part, f"foot_{name_suffix}", STEEL, "Foot plate")
    for i, (px, py) in enumerate(((36, 26), (36, -26), (90, 26), (90, -26))):
        pad = box(30, 22, 5, px * flip, py, -50)
        pad = pad.rotate((0, 0, 0), (0, 1, 0), angle).translate((x, 0, z_hinge))
        model.add(pad, f"pad_{name_suffix}_{i}", MAGNET, "Permanent magnet pad")


def build_diaphragm(folded: bool = False) -> Model:
    pose = "folded" if folded else "extended"
    angle = 108 if folded else 0
    model = Model(
        f"diaphragm_{pose}",
        "IR-12",
        f"Diaphragm steel box-girder climber ({pose})",
        [
            "Inchworm for steel boxes: floor drive where a floor exists, feet on webs and overhead.",
            "Permanent magnets with a mechanical rotate-to-release. Power loss stays attached.",
            "Folded pose passes a 450 mm manhole. Extended pose crosses a diaphragm bay.",
            "Localisation is diaphragm count against the as-built drawing.",
            "Shown pose: " + pose + ".",
        ],
        [
            ("Manhole", "450 mm, folded"),
            ("Mass target", "under 12 kg"),
            ("Adhesion", "Factor 3 on overhead peel, painted steel"),
            ("Sensors", "0.1 mm/pixel camera, spot UT or EMAT"),
        ],
    )
    _foot(40, 48, angle, "rear", model, flip=-1)
    _foot(280, 48, -angle, "front", model, flip=1)
    model.add(box(150, 96, 56, 160, 0, 78), "body", STEEL, "Central body")
    for wx in (-40, -12, 12, 40):
        for wy, side in ((58, "l"), (-58, "r")):
            model.add(cyl_y(18, 22, 160 + wx, wy, 18), f"roll_{side}_{wx}", RUBBER, "Floor wheel")
    for yy, tag in ((16, "a"), (-16, "b")):
        model.add(cylinder_between((48, yy, 48), (100, yy, 70), 5), f"link_rear_{tag}", DARK, "Rear link")
        model.add(cylinder_between((220, yy, 70), (272, yy, 48), 5), f"link_front_{tag}", DARK, "Front link")
    model.add(box(36, 28, 24, 160, 0, 114), "cam_mount", DARK, "Camera mount")
    body, lens = camera(190, 0, 114, 0.65, "x")
    model.add(body, "cam", DARK, "Inspection camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    model.add(cyl_z(6, 14, 150, 0, 52), "ut", SENSOR, "Spot thickness probe")
    return model


def build_skin() -> Model:
    model = Model(
        "skin",
        "IR-04",
        "Skin blade contact crawler",
        [
            "Vacuum crawler sent only to stations a drone screen has already flagged.",
            "Six cups in three pairs. One pair can be reseated while the others hold.",
            "Pulse-echo wheel probe for spar cap and bondline. The thermography head is the second payload.",
            "Cup diameter is limited by the local leading-edge radius.",
            "Worst case for adhesion is the underside of a blade parked near vertical.",
        ],
        [
            ("Mass target", "under 8 kg"),
            ("Hold", "ΔP × area, factor 3, one cup leaked"),
            ("NDT", "Pulse-echo wheel, water or dry coupled"),
            ("Coordinate", "Metres from the blade root"),
        ],
    )
    _hull(model, 420, 70, 40, 0, 0, 132, name="spine", desc="Spine", wall=3)
    model.add(cyl_x(6, 380, 0, 0, 156), "manifold", DARK, "Vacuum manifold")
    model.add(cyl_x(16, 70, -90, 0, 156), "reservoir", ALLOY, "Vacuum reservoir")
    cups = [(-150, -125), (-150, 125), (0, -125), (0, 125), (150, -125), (150, 125)]
    for i, (x, y) in enumerate(cups):
        hip_y = y * 0.22
        knee_y = y * 0.62
        model.add(box(24, 16, 14, x, hip_y, 116), f"hip_{i}", DARK, "Hip bracket")
        model.add(cylinder_between((x, hip_y, 108), (x, knee_y, 64), 5.5), f"upper_{i}", ALLOY, "Upper leg")
        model.add(cyl_x(7, 12, x, knee_y, 64), f"knee_{i}", DARK, "Knee joint")
        model.add(cylinder_between((x, knee_y, 64), (x, y, 26), 4.5), f"lower_{i}", ALLOY, "Lower leg")
        model.add(suction_cup(x, y, 0, 56), f"cup_{i}", CUP, "Suction cup")
    model.add(cyl_y(26, 36, 0, 0, 26), "ut_wheel", SENSOR, "Ultrasonic wheel probe")
    model.add(box(50, 40, 22, 0, 0, 108), "probe_body", SENSOR, "Probe body")
    model.add(box(36, 28, 18, -40, 0, 118), "thermal", SENSOR, "Thermography head")
    body, lens = camera(210, 0, 128, 0.7, "x")
    model.add(body, "cam", DARK, "Camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    model.add(cyl_x(10, 24, -240, 0, 128), "gland", BRONZE, "Tether gland")
    return model


def build_sheath() -> Model:
    model = Model(
        "sheath",
        "IR-05",
        "Sheath cable-rider",
        [
            "Closer-look tool for a de-energised cable in a tunnel or spare duct.",
            "The corridor's thermometer is a fibre DTS system, not this robot.",
            "Rollers stay on the jacket. The robot does not touch a conductor.",
            "Cable shown is reference geometry, 80 mm jacket, not part of the supply.",
        ],
        [
            ("Robot length", "240 mm"),
            ("Jacket", "80 mm reference"),
            ("Sensors", "Jacket camera, dielectric pad"),
            ("State", "De-energised only"),
        ],
    )
    model.add(cyl_x(40, 760, 0, 0, 0), "reference_cable", REF, "Reference cable jacket")
    for x, tag in ((-70, "aft"), (70, "fwd")):
        sleeve = cyl_x(58, 36, x, 0, 0).cut(cyl_x(44, 42, x, 0, 0))
        sleeve = sleeve.cut(box(50, 130, 70, x, 0, -40))
        model.add(sleeve, f"clamp_{tag}", STEEL, "Split roller clamp")
        for ang in (40, 140, 220, 320):
            rad = math.radians(ang)
            ry = 40 * math.sin(rad)
            rz = 40 * math.cos(rad)
            model.add(cyl_x(8, 16, x, ry, rz), f"roller_{tag}_{ang}", RUBBER, "Jacket roller")
    model.add(box(70, 34, 24, 0, 0, 64), "body", DARK, "Instrument body")
    model.add(cyl_z(5, 36, 0, 0, 52), "hinge", ALLOY, "Carriage hinge")
    model.add(box(36, 20, 10, 0, 0, 44), "dielectric", SENSOR, "Dielectric pad")
    body, lens = camera(0, 0, 88, 0.6, "x")
    model.add(body, "cam", DARK, "Camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    return model


def build_index() -> Model:
    model = Model(
        "index",
        "IR-06",
        "Index tubesheet machine",
        [
            "Fixed to the channel head. Not a crawler. A 19 mm tube will not hold a robot.",
            "Vision confirms the pitch map. The same carriage cleans, then inserts IRIS or eddy current.",
            "A tube is finished when the NDE trace is interpretable.",
            "People stay out of the blast path. Prefer gas-free before electric NDE.",
        ],
        [
            ("Shown pattern", "8 × 6 tubes, 28 mm pitch, 19 mm bore"),
            ("Plate", "360 × 280 × 32 mm layout coupon"),
            ("Process", "Lance, then probe, same index"),
            ("Interlock", "Pump and feeder cannot run together unguarded"),
        ],
    )
    plate = box(360, 280, 32, 0, 0, 16)
    xs = [-(3.5) * 28 + i * 28 for i in range(8)]
    ys = [-(2.5) * 28 + i * 28 for i in range(6)]
    holes = (
        cq.Workplane("XY")
        .pushPoints([(x, y) for x in xs for y in ys])
        .circle(9.5)
        .extrude(40)
        .translate((0, 0, 0))
    )
    model.add(plate.cut(holes), "tubesheet", STEEL, "Tubesheet coupon")
    for x, y in ((-200, -160), (-200, 160), (200, -160), (200, 160)):
        model.add(box(28, 28, 200, x, y, 132), f"post_{x}_{y}", FRAME, "Gantry post")
    model.add(box(430, 24, 20, 0, -160, 220), "rail_f", ALLOY, "Gantry rail")
    model.add(box(430, 24, 20, 0, 160, 220), "rail_a", ALLOY, "Gantry rail")
    model.add(box(40, 344, 28, 0, 0, 236), "bridge", DARK, "Index bridge")
    model.add(box(70, 80, 48, 0, 0, 180), "feeder", BRONZE, "Lance feeder")
    model.add(cyl_z(7, 150, 0, 0, 90), "lance", ALLOY, "Flex lance")
    model.add(cyl_z(8, 90, 28, 0, 120), "probe", SENSOR, "IRIS or ECT probe")
    model.add(box(36, 30, 20, 28, 0, 176), "probe_clamp", DARK, "Probe clamp")
    model.add(cyl_z(11, 16, 0, 0, 48), "lance_bush", BRONZE, "Lance guide bush")
    model.add(box(28, 22, 18, 48, 0, 196), "map_cam", DARK, "Tubesheet camera")
    model.add(cyl_z(6, 10, 48, 0, 184), "map_lens", LENS, "Tubesheet camera lens")
    for x, y in ((-200, -160), (-200, 160), (200, -160), (200, 160)):
        sign = 1 if y > 0 else -1
        model.add(box(36, 14, 12, x, y - sign * 22, 38), f"clamp_{x}_{y}", DARK, "Flange clamp")
    return model


def build_row() -> Model:
    model = Model(
        "row",
        "IR-13",
        "Row irrigation survey platform",
        [
            "Ground vehicle for drip lines. A 16 mm lateral is not an in-pipe robot.",
            "Thermal camera compares soil beside the line with the neighbouring plants and last week.",
            "Justified when a patrol platform already exists. A hand camera is the same sensor.",
            "Buried mains that fail a surface search use Elbow or a larger tractor, with a hydrophone.",
        ],
        [
            ("Envelope", "640 × 430 × 420 mm"),
            ("Body width", "430 mm, greenhouse aisle"),
            ("Sensor", "Thermal plus visible, looking at the row"),
            ("Coordinate", "Row and waypoint"),
        ],
    )
    _hull(model, 460, 320, 120, 0, 0, 150, name="body", desc="Body", wall=5)
    model.add(cyl_y(12, 400, -180, 0, 70), "axle_rear", STEEL, "Rear axle")
    model.add(cyl_y(12, 400, 180, 0, 70), "axle_front", STEEL, "Front axle")
    for x in (-180, 180):
        for y in (-180, 180):
            model.add(cyl_y(70, 36, x, y, 70), f"wheel_{x}_{y}", RUBBER, "Wheel")
    model.add(cyl_z(18, 160, 40, 0, 250), "mast", ALLOY, "Sensor mast")
    model.add(box(70, 50, 40, 40, 0, 360), "head", DARK, "Thermal camera head")
    model.add(cyl_y(14, 20, 40, 36, 360), "thermal", SENSOR, "Thermal lens")
    model.add(cyl_y(8, 12, 40, 36, 340), "visible", LENS, "Visible lens")
    return model


def build_duct() -> Model:
    model = Model(
        "duct",
        "IR-14",
        "Duct hygiene crawler",
        [
            "Under 120 mm tall and under 200 mm wide for trunk ducts.",
            "Particle counter and raking-light stills before any brush or vacuum runs.",
            "A flying cage is only for vertical risers larger than about 400 mm.",
            "Thermal leak finding needs a real temperature difference. An isothermal duct will not show one.",
        ],
        [
            ("Envelope", "280 × 180 × 110 mm"),
            ("Range", "Tether past a few bends"),
            ("Sensors", "Front and rear cameras, particle counter, humidity, raking light"),
            ("Standard", "Feed an existing hygiene grade, do not invent one"),
        ],
    )
    y = 70
    _track_vehicle(model, length=230, height=70, width=28, y=y, thick=8, wheel_n=3)
    _track_vehicle(model, length=230, height=70, width=28, y=-y, thick=8, wheel_n=3)
    _hull(model, 160, 96, 34, 0, 0, 78, wall=3)
    model.add(box(60, 40, 24, -20, 0, 102), "counter", SENSOR, "Particle counter")
    model.add(box(22, 16, 12, 20, 28, 100), "humidity", SENSOR, "Humidity sensor")
    model.add(cyl_x(5, 16, 108, 18, 72), "rake", LENS, "Raking light")
    model.add(box(18, 14, 12, 88, 18, 72), "close_cam", DARK, "Close-up camera")
    for x, fwd, tag in ((95, "x", "front"), (-95, "-x", "rear")):
        body, lens = camera(x, 0, 78, 0.55, fwd)
        model.add(body, f"cam_{tag}", DARK, "Camera")
        model.add(lens, f"lens_{tag}", LENS, "Camera lens")
    return model


def build_ward() -> Model:
    model = Model(
        "ward",
        "IR-15",
        "Ward air-sampling platform",
        [
            "A moving sample point on a known route: rooms, corridors, and air returns.",
            "CO2 and particles are ventilation proxies. A named pathogen needs the cartridge and a lab.",
            "The platform does not declare a ward safe.",
            "Indoor localisation is ordinary SLAM or UWB, which a pipe does not allow.",
        ],
        [
            ("Base", "420 mm diameter × 180 mm"),
            ("Mast", "to 560 mm"),
            ("Payload", "CO2, PM2.5, T, RH, barcoded cartridge"),
            ("Route", "Rooms and HVAC returns"),
        ],
    )
    model.add(shell_cyl_z(210, 150, 0, 0, 105, 8), "base", STEEL, "Mobile base")
    model.add(cyl_z(198, 6, 0, 0, 178), "base_lid", DARK, "Base lid")
    model.add(cyl_y(60, 30, 0, 195, 60), "wheel_l", RUBBER, "Drive wheel")
    model.add(cyl_y(60, 30, 0, -195, 60), "wheel_r", RUBBER, "Drive wheel")
    model.add(cyl_x(22, 20, 180, 0, 30), "castor", RUBBER, "Castor")
    model.add(cyl_z(16, 220, 0, 0, 280), "mast", ALLOY, "Sample mast")
    model.add(box(80, 60, 40, 0, 0, 420), "head", SENSOR, "Sensor head")
    for i, y in enumerate((-28, 0, 28)):
        model.add(box(22, 16, 36, 36, y, 400), f"cartridge_{i}", BRONZE, "Sample cartridge")
    model.add(cyl_z(28, 16, -40, 0, 188), "lidar", DARK, "Navigation lidar")
    return model


def build_void() -> Model:
    model = Model(
        "void",
        "IR-16",
        "Void search snake",
        [
            "Tethered continuum robot for one void a rescuer points at.",
            "40–60 mm body, 5–10 m reach. Six modules are drawn; the rest repeat.",
            "Head carries a camera, microphone, speaker, and CO2.",
            "Metres of tether from a named opening is the coordinate.",
            "Procedure includes cut-and-leave if a pull would move the pile. Joints go limp unpowered.",
        ],
        [
            ("Module", "72 mm × 46 mm diameter"),
            ("Shown", "6 modules, about 0.55 m"),
            ("Design reach", "8 m by repeating the module"),
            ("Head", "Camera, mic, speaker, CO2"),
        ],
    )
    n = 6
    yaw = 0.0
    x, y, z = 0.0, 0.0, 40.0
    heading = 0.0
    points = [(x, y, z)]
    for i in range(n):
        heading += math.radians(7)
        step = 84
        x += step * math.cos(heading)
        y += step * math.sin(heading)
        points.append((x, y, z))
        model.add(
            cyl_x(20, 58, 0, 0, 0)
            .rotate((0, 0, 0), (0, 0, 1), math.degrees(heading))
            .translate((x - 26 * math.cos(heading), y - 26 * math.sin(heading), z)),
            f"segment_{i}",
            STEEL,
            "Body segment",
        )
        bellows = cyl_x(26, 8, 0, 0, 0).rotate((0, 0, 0), (0, 0, 1), math.degrees(heading)).translate((x, y, z))
        model.add(bellows, f"joint_{i}", DARK, "Limp joint")
    # Head at the last point, along heading.
    hx = x + 40 * math.cos(heading)
    hy = y + 40 * math.sin(heading)
    head = cyl_x(25, 48, 0, 0, 0).rotate((0, 0, 0), (0, 0, 1), math.degrees(heading)).translate((hx, hy, z))
    model.add(head, "head", DARK, "Head")
    lens = cyl_x(8, 10, 0, 0, 0).rotate((0, 0, 0), (0, 0, 1), math.degrees(heading)).translate(
        (hx + 28 * math.cos(heading), hy + 28 * math.sin(heading), z)
    )
    model.add(lens, "lens", LENS, "Head camera")
    model.add(box(16, 16, 12, hx, hy, z + 22), "co2", SENSOR, "CO2 cell")
    model.add(cyl_x(6, 30, -20, 0, z), "tether", BRONZE, "Tether boot")
    return model


def build_chainage() -> Model:
    model = Model(
        "chainage",
        "IR-17",
        "Chainage hardware kit",
        [
            "The product of every vehicle is a reading tied to an arc length, with an uncertainty.",
            "Payout is the length. The load cell corrects stretch. Wheels only interpolate.",
            "The sonde ties that length to a surface coordinate. Acoustic range resets it at a shaft.",
            "State is arc length, a slip bias, and clock angle. Not a free 6-degree pose.",
            "Four instruments drawn side by side. They are a kit, not one vehicle.",
        ],
        [
            ("Sonde", "33 kHz class, 40 × 80 mm"),
            ("Reel", "Encoder on the drum shaft, load cell on the fairlead"),
            ("Acoustic", "Range to a manhole or a portal"),
            ("Filter", "Particle filter on arc length, publish ±"),
        ],
    )
    # Surface receiver. This is the person walking above a buried asset.
    model.add(box(160, 120, 90, -420, 0, 45), "receiver_body", STEEL, "Surface receiver")
    model.add(cyl_z(46, 14, -420, 0, 100), "coil", BRONZE, "Receiver coil")
    model.add(cyl_z(8, 180, -470, 0, 90), "mast", ALLOY, "Receiver staff")
    # Reel. The encoder is on the drum axis, so payout is a length, not a guess.
    model.add(box(300, 220, 16, 0, 0, 8), "reel_base", FRAME, "Reel base")
    model.add(box(12, 200, 200, -130, 0, 120), "cheek_l", STEEL, "Reel cheek")
    model.add(box(12, 200, 200, 130, 0, 120), "cheek_r", STEEL, "Reel cheek")
    model.add(cyl_y(150, 10, 0, -78, 150), "flange_a", DARK, "Drum flange")
    model.add(cyl_y(150, 10, 0, 78, 150), "flange_b", DARK, "Drum flange")
    model.add(cyl_y(70, 140, 0, 0, 150), "drum", ALLOY, "Tether drum")
    model.add(cyl_y(112, 120, 0, 0, 150), "pack", RUBBER, "Wound tether")
    model.add(cyl_y(8, 70, 0, 115, 150), "drum_shaft", STEEL, "Drum shaft")
    model.add(box(36, 28, 28, 0, 158, 150), "encoder", SENSOR, "Payout encoder")
    model.add(cyl_y(4, 180, 0, 0, 250), "level_screw", ALLOY, "Level-wind screw")
    model.add(box(22, 16, 16, 0, 24, 250), "level_traveler", BRONZE, "Level-wind traveler")
    model.add(cyl_z(12, 40, 0, 130, 70), "fairlead", BRONZE, "Fairlead roller")
    model.add(box(36, 24, 20, 0, 130, 26), "load_cell", SENSOR, "Tether load cell")
    # Sonde, and the acoustic fix that does not drift between sondes.
    model.add(cyl_x(20, 80, 420, 0, 28), "sonde", SENSOR, "Sonde capsule")
    model.add(cyl_x(8, 16, 468, 0, 28), "sonde_nose", DARK, "Sonde nose")
    model.add(cyl_z(28, 18, 580, 0, 16), "acoustic", SENSOR, "Acoustic range transducer")
    model.add(cyl_z(16, 6, 580, 0, 28), "acoustic_face", DARK, "Transducer face")
    return model


def _radial(ang, r0, r1, radius):
    a = math.radians(ang)
    return cylinder_between(
        (0, r0 * math.cos(a), r0 * math.sin(a)),
        (0, r1 * math.cos(a), r1 * math.sin(a)),
        radius,
    )


def _yaw_place(shape, x, y, yaw_deg, z=0.0):
    return shape.rotate((0, 0, 0), (0, 0, 1), yaw_deg).translate((x, y, z))


def _elbow_module(model: Model, x, yaw_deg, tag, oy=0.0, z=0.0):
    """One wall-press module. Body axis +X, spring arms at 120°, wheels on an 88 mm circle."""
    reach = 35.0

    def place(shape):
        return _yaw_place(shape, x, oy, yaw_deg, z)

    model.add(place(cyl_x(18, 48, 0, 0, 0)), f"body_{tag}", STEEL, "Module body")
    for i, ang in enumerate((90, 210, 330)):
        a = math.radians(ang)
        model.add(place(_radial(ang, 18.5, 24.0, 3.4)), f"spring_{tag}_{i}", DARK, "Arm torsion spring")
        model.add(place(_radial(ang, 23.0, 31.0, 1.5)), f"arm_{tag}_{i}", ALLOY, "Spring arm")
        model.add(place(cyl_x(9, 10, 0, reach * math.cos(a), reach * math.sin(a))), f"wheel_{tag}_{i}", RUBBER, "Drive wheel")
    if tag == "0":
        clutch = cyl_x(22, 4, 0, 0, 0).cut(cyl_x(18.6, 6, 0, 0, 0))
        model.add(place(clutch), "clutch", BRONZE, "Freewheel clutch")
    if tag == "1":
        model.add(place(cyl_x(21, 5, 0, 0, 0).cut(cyl_x(18.4, 7, 0, 0, 0))), "roll_ring", ALLOY, "Driven roll ring")
        model.add(place(cyl_x(5.5, 14, 0, 0, 26)), "roll_motor", BRONZE, "Roll drive")


def _add_joint(model: Model, x, y, yaw, kind, tag, z=0.0):
    """Passive torsion spring, or a motor, an elastomer, and an output hinge."""

    def place(shape):
        return _yaw_place(shape, x, y, yaw, z)

    if kind == "passive":
        model.add(place(cyl_z(3.0, 26, 0, 0, 0)), f"pin_{tag}", STEEL, "Torsion-joint pin")
        model.add(place(cyl_z(8.0, 9, 0, 0, 0).cut(cyl_z(4.2, 12, 0, 0, 0))), f"tspring_{tag}", DARK, "Passive torsion spring")
        model.add(place(box(14, 3.0, 16, 0, 10, 0)), f"cheek_{tag}a", ALLOY, "Joint cheek")
        model.add(place(box(14, 3.0, 16, 0, -10, 0)), f"cheek_{tag}b", ALLOY, "Joint cheek")
        return
    model.add(place(cyl_x(9, 10, -6, 0, 0)), f"motor_{tag}", BRONZE, "Series-elastic motor")
    model.add(place(cyl_x(6.5, 6, 3, 0, 0)), f"elastic_{tag}", RUBBER, "Elastomer element")
    model.add(place(cyl_z(3.0, 20, 9, 0, 0)), f"pin_{tag}", STEEL, "Output hinge pin")
    model.add(place(box(10, 2.8, 13, 9, 8.5, 0)), f"cheek_{tag}a", ALLOY, "Joint cheek")
    model.add(place(box(10, 2.8, 13, 9, -8.5, 0)), f"cheek_{tag}b", ALLOY, "Joint cheek")


def _along(x, y, yaw, dist):
    a = math.radians(yaw)
    return x + dist * math.cos(a), y + dist * math.sin(a)


def _add_elbow_ends(model, rear, front, z=0.0):
    """Camera, lamps, and sonde. rear and front are (x, y, yaw) of those modules."""
    rx, ry, ryaw = rear
    fx, fy, fyaw = front
    nx, ny = _along(fx, fy, fyaw, 46)
    model.add(_yaw_place(cyl_x(15, 26, 0, 0, 0), nx, ny, fyaw, z), "nose", DARK, "Camera nose")
    lx, ly = _along(fx, fy, fyaw, 62)
    model.add(_yaw_place(cyl_x(6, 8, 0, 0, 0), lx, ly, fyaw, z), "lens", LENS, "Forward camera")
    a = math.radians(fyaw)
    for i, side in enumerate((-1.0, 1.0)):
        px = lx + side * 11.0 * (-math.sin(a))
        py = ly + side * 11.0 * math.cos(a)
        model.add(_yaw_place(cyl_x(3.2, 6, 0, 0, 0), px, py, fyaw, z), f"lamp_{i}", LENS, "Lamp")
    sx, sy = _along(rx, ry, ryaw, -48)
    model.add(cyl_z(12, 8, sx, sy, z + 24), "sonde", SENSOR, "Sonde coil")


def _elbow_notes(pose: str) -> list[str]:
    notes = [
        "Three modules, each rigid piece under 0.7 of the bore, for sharp 90° elbows.",
        "Rear joint is a passive torsion spring. The middle joint is a motor and an elastomer.",
        "The roll ring turns that active joint into the plane of the bend. Bend passage complies.",
        "A tee is different: stop, take the branch from the operator, then hold the joint angle.",
        "Freewheel clutch so a pull-home does not strip the gears. Camera, lamps, and a sonde.",
        "Nominal wheel envelope 88 mm inside a 75–100 mm bore.",
    ]
    if pose == "tee choice":
        notes[3] = "This pose is the choice. The nose is in the branch. The rear module is still in the main."
    return notes


def build_elbow(in_bend: bool = False, in_tee: bool = False) -> Model:
    pose = "tee choice" if in_tee else "bend fit" if in_bend else "straight"
    pipe_note = "ID 100 tee, branch along Y" if in_tee else "ID 100, 1.5 D" if in_bend else "None on this sheet"
    model = Model(
        f"elbow_{'tee' if in_tee else 'bend' if in_bend else 'straight'}",
        "IR-18",
        f"Elbow small-pipe crawler ({pose})",
        _elbow_notes(pose),
        [
            ("Module", "48 mm long, 36 mm body diameter"),
            ("Envelope over wheels", "88 mm"),
            ("Joints", "Passive torsion, series-elastic, driven roll"),
            ("Mass target", "under 0.8 kg"),
            ("Range", "40 m, about ten elbows, 4–6 mm tether"),
            ("Pipe shown", pipe_note),
        ],
    )
    if in_tee:
        # Main run along X, branch along +Y. Both ID 100. Open at the junction.
        outer = cyl_x(58, 360, 0, 0, 0).union(cyl_y(58, 240, 0, 100, 0))
        inner = cyl_x(50, 380, 0, 0, 0).union(cyl_y(50, 280, 0, 110, 0))
        model.add(outer.cut(inner), "reference_tee", REF, "Reference tee, ID 100")
        rear = (-90.0, 0.0, 0.0)
        mid = (-20.0, 0.0, 8.0)
        front = (0.0, 74.0, 90.0)
        for (x, y, yaw), tag in ((rear, "0"), (mid, "1"), (front, "2")):
            _elbow_module(model, x, yaw, tag, oy=y)
        _add_joint(model, -55, 0, 4, "passive", "rear")
        _add_joint(model, -10, 37, 75, "elastic", "mid")
        _add_elbow_ends(model, rear, front)
        return _lift(model, 50)

    if not in_bend:
        stations = ((-70.0, 0.0, 0.0, "0"), (0.0, 0.0, 0.0, "1"), (70.0, 0.0, 0.0, "2"))
        for x, y, yaw, tag in stations:
            _elbow_module(model, x, yaw, tag, oy=y)
        _add_joint(model, -35, 0, 0, "passive", "rear")
        _add_joint(model, 35, 0, 0, "elastic", "mid")
        _add_elbow_ends(model, (-70, 0, 0), (70, 0, 0))
        return _lift(model, 50)

    # 1.5 D elbow, ID 100. Centerline is a quarter circle of radius 150
    # from (150, 0) to (0, 150). Modules follow that centerline.
    radius = 150.0
    model.add(pipe_elbow(radius, 50, 58, 90), "reference_elbow", REF, "Reference elbow, ID 100")
    thetas = (18.0, 45.0, 72.0)
    stations = []
    for i, theta_deg in enumerate(thetas):
        theta = math.radians(theta_deg)
        cx = radius * math.cos(theta)
        cy = radius * math.sin(theta)
        yaw = 90 + theta_deg
        _elbow_module(model, cx, yaw, str(i), oy=cy)
        stations.append((cx, cy, yaw))
    _add_joint(model, radius * math.cos(math.radians(31.5)), radius * math.sin(math.radians(31.5)), 90 + 31.5, "passive", "rear")
    _add_joint(model, radius * math.cos(math.radians(58.5)), radius * math.sin(math.radians(58.5)), 90 + 58.5, "elastic", "mid")
    _add_elbow_ends(model, stations[0], stations[2])
    return model


def _lift(model: Model, dz: float) -> Model:
    lifted = Model(model.key, model.number, model.title, model.notes, model.spec_rows)
    for name, shape, color, desc in model.parts:
        lifted.add(shape.translate((0, 0, dz)), name, color, desc)
    return lifted


def build_sump() -> Model:
    model = Model(
        "sump",
        "IR-19",
        "Sump-C hydrocarbon tank cleaner",
        [
            "Hydraulic in the tank. Power pack, pump motor, and electrics stay outside Zone 0.",
            "The robot is a positioned suction mouth. It breaks yield stress locally and does not bucket the sludge.",
            "Folds through a 600 mm manhole. Width 560 mm, height 380 mm in this layout.",
            "Rubber tracks and low ground pressure. Magnets are not the way across soft sludge.",
            "In black crude the scanning sonar is the eye. A camera is omitted on this layout.",
            "Shore crude certification is a notified-body item and will change materials. Start that before tooling.",
        ],
        [
            ("Envelope", "900 × 560 × 380 mm"),
            ("Mass target", "40–70 kg"),
            ("Access", "600 mm manhole"),
            ("Process", "Auger, 75 mm hose, external screw pump"),
            ("Certification path", "Ex h, IIB, T4, Zone 0"),
        ],
    )
    y = 240
    _track_vehicle(model, length=820, height=180, width=80, y=y, thick=16, wheel_n=5)
    _track_vehicle(model, length=820, height=180, width=80, y=-y, thick=16, wheel_n=5)
    _hull(model, 640, 400, 150, -20, 0, 230, name="body", desc="Hydraulic body", wall=6)
    # Auger across the front, axis along Y.
    drum = cyl_y(55, 320, 430, 0, 140)
    paddles = []
    for i in range(7):
        paddle = box(16, 22, 50, 430, -140 + i * 46, 188)
        paddle = paddle.rotate((430, -140 + i * 46, 140), (430, -139 + i * 46, 140), 40 * i)
        paddles.append(paddle)
    model.add(union_all([drum, *paddles]), "auger", DARK, "Yield-stress auger")
    model.add(box(90, 90, 56, 340, 0, 170), "mouth", FRAME, "Suction mouth")
    model.add(cyl_x(38, 90, -380, 0, 200), "hose", BRONZE, "75 mm suction port")
    model.add(box(140, 90, 44, -80, 0, 330), "manifold", FRAME, "Hydraulic manifold")
    model.add(cyl_z(10, 36, -40, 32, 300), "hyd_a", BRONZE, "Hydraulic coupling")
    model.add(cyl_z(10, 36, -40, -32, 300), "hyd_b", BRONZE, "Hydraulic return")
    sonar = cyl_x(48, 90, 300, 0, 250).rotate((300, 0, 250), (300, 1, 250), -16)
    model.add(sonar, "sonar", SENSOR, "Scanning sonar")
    return model


def build_sump_b() -> Model:
    """Electric ballast-mud dredge. Gas-tested tank only. Not the Zone 0 machine."""
    model = Model(
        "sump_b",
        "IR-21",
        "Sump-B ballast mud dredge",
        [
            "Electric tracks. Enters only after the tank is gas-tested and monitored.",
            "Ballast mud, not crude. A camera works in this water. Sump-C is the hydrocarbon machine.",
            "The robot is a suction mouth. Spoil leaves through the hose. It does not carry a bucket.",
            "Width stays under 420 mm so it passes a ballast manhole in one piece.",
            "Bay inspects the steel. This machine removes the mud. They are not the same vehicle.",
        ],
        [
            ("Envelope", "About 700 × 400 × 300 mm"),
            ("Power", "Electric, tether, gas-freed tank only"),
            ("Access", "Ballast manhole, 450 to 600 mm"),
            ("Process", "Auger, suction mouth, hose to a deck pump"),
            ("Sense", "Camera, because the water can be seen through"),
        ],
    )
    y = 155
    _track_vehicle(model, length=560, height=130, width=50, y=y, thick=12, wheel_n=4)
    _track_vehicle(model, length=560, height=130, width=50, y=-y, thick=12, wheel_n=4)
    _hull(model, 400, 240, 100, -10, 0, 165, name="body", desc="Electric hull", wall=5)
    model.add(cyl_x(28, 70, -40, 70, 230), "motor_l", DARK, "Track motor")
    model.add(cyl_x(28, 70, -40, -70, 230), "motor_r", DARK, "Track motor")
    model.add(cyl_y(40, 220, 300, 0, 110), "auger", DARK, "Mud auger")
    model.add(box(70, 70, 44, 230, 0, 130), "mouth", FRAME, "Suction mouth")
    model.add(cyl_x(28, 80, -250, 0, 160), "hose", BRONZE, "Suction hose port")
    model.add(cyl_x(14, 28, -230, 0, 175), "gland", BRONZE, "Tether gland")
    body, lens = camera(200, 0, 200, 0.7, "x")
    model.add(body, "cam", DARK, "Water camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    return model


def build_reel() -> Model:
    model = Model(
        "reel",
        "IR-20",
        "Survey tether reel",
        [
            "Shared ground equipment for Section, Skid, Dredge, and the magnet crawlers.",
            "Drum encoder is a localisation instrument, not only a cable counter.",
            "Break strength of the tether is above the pull needed to recover a dead vehicle.",
            "Elbow uses a smaller 40 m reel of the same layout, 4–6 mm sheath.",
        ],
        [
            ("Flange", "340 mm"),
            ("Drum core", "140 mm"),
            ("Frame", "420 × 300 mm base"),
            ("Shown capacity", "Section class, up to 300 m of survey tether"),
        ],
    )
    model.add(box(420, 300, 18, 0, 0, 9), "base", FRAME, "Base frame")
    model.add(box(16, 240, 280, -160, 0, 158), "cheek_l", STEEL, "Side cheek")
    model.add(box(16, 240, 280, 160, 0, 158), "cheek_r", STEEL, "Side cheek")
    model.add(cyl_y(170, 12, 0, -90, 200), "flange_a", DARK, "Flange")
    model.add(cyl_y(170, 12, 0, 90, 200), "flange_b", DARK, "Flange")
    model.add(cyl_y(70, 160, 0, 0, 200), "drum", ALLOY, "Drum")
    model.add(cyl_y(125, 140, 0, 0, 200), "pack", RUBBER, "Wound tether")
    model.add(box(40, 32, 32, 190, 0, 200), "encoder", SENSOR, "Payout encoder")
    model.add(box(80, 40, 30, 0, 170, 80), "fairlead", BRONZE, "Fairlead")
    model.add(cyl_z(14, 24, 0, 170, 100), "roller", DARK, "Fairlead roller")
    return model


def build_main() -> Model:
    """Larger tractor for a buried irrigation main. Elbow covers the small bore."""
    model = Model(
        "main",
        "IR-22",
        "Main buried-irrigation leak tractor",
        [
            "Buried mains of about 200 mm and up, after a surface search has failed.",
            "A bore under 200 mm uses Elbow. A 16 mm drip lateral is not an in-pipe machine.",
            "The hydrophone is the leak sensor. The camera confirms a joint. The pressure tap records the local drop.",
            "A sonde lets the surface crew mark the dig. The tether is the retrieval path.",
            "Row surveys the drip line from the soil. This machine enters the main.",
        ],
        [
            ("Envelope", "About 300 × 120 × 110 mm"),
            ("Access", "200 mm main and larger"),
            ("Sensors", "Hydrophone, pressure tap, camera, sonde"),
            ("Range", "Tethered, with a known outlet for retrieval"),
        ],
    )
    y = 42
    _track_vehicle(model, length=230, height=68, width=22, y=y, thick=8, wheel_n=3)
    _track_vehicle(model, length=230, height=68, width=22, y=-y, thick=8, wheel_n=3)
    _hull(model, 168, 62, 36, -6, 0, 78, name="body", desc="Sealed hull", wall=3)
    body, lens = camera(92, 0, 78, 0.55, "x")
    model.add(body, "cam", DARK, "Forward camera")
    model.add(lens, "cam_lens", LENS, "Camera lens")
    model.add(cyl_x(11, 28, 78, 0, 52), "hydrophone", SENSOR, "Leak hydrophone")
    model.add(cyl_z(6, 16, 40, 18, 58), "pressure", BRONZE, "Pressure tap")
    model.add(cyl_x(8, 36, -78, 0, 70), "sonde", SENSOR, "Sonde")
    model.add(cyl_x(9, 22, -108, 0, 74), "gland", BRONZE, "Tether gland")
    return model


BUILDERS = [
    ("IR-01_section_deployed", lambda: build_section(True)),
    ("IR-01_section_stowed", lambda: build_section(False)),
    ("IR-02_plate", build_plate),
    ("IR-03_bay", build_bay),
    ("IR-04_skin", build_skin),
    ("IR-05_sheath", build_sheath),
    ("IR-06_index", build_index),
    ("IR-07_stride", build_stride),
    ("IR-08_skid", build_skid),
    ("IR-09_dredge", build_dredge),
    ("IR-10_cess", build_cess),
    ("IR-11_cell", build_cell),
    ("IR-12_diaphragm_extended", lambda: build_diaphragm(False)),
    ("IR-12_diaphragm_folded", lambda: build_diaphragm(True)),
    ("IR-13_row", build_row),
    ("IR-14_duct", build_duct),
    ("IR-15_ward", build_ward),
    ("IR-16_void", build_void),
    ("IR-17_chainage", build_chainage),
    ("IR-18_elbow", lambda: build_elbow(False)),
    ("IR-18_elbow_bend_fit", lambda: build_elbow(True)),
    ("IR-18_elbow_tee", lambda: build_elbow(in_tee=True)),
    ("IR-19_sump", build_sump),
    ("IR-20_reel", build_reel),
    ("IR-21_sump_b", build_sump_b),
    ("IR-22_main", build_main),
]
