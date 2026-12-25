"""Shared solid helpers. Units are millimetres."""

from __future__ import annotations

import math

import cadquery as cq
import numpy as np

STEEL = (0.42, 0.45, 0.47)
DARK = (0.20, 0.22, 0.24)
RUBBER = (0.12, 0.12, 0.13)
MAGNET = (0.58, 0.18, 0.16)
SENSOR = (0.22, 0.34, 0.46)
BRONZE = (0.62, 0.45, 0.28)
LENS = (0.07, 0.10, 0.14)
ALLOY = (0.68, 0.70, 0.72)
FRAME = (0.30, 0.33, 0.32)
CUP = (0.16, 0.16, 0.17)
REF = (0.78, 0.79, 0.80)


class Model:
    def __init__(self, key: str, number: str, title: str, notes: list[str], spec_rows: list[tuple[str, str]]):
        self.key = key
        self.number = number
        self.title = title
        self.notes = notes
        self.spec_rows = spec_rows
        self.parts: list[tuple[str, object, tuple, str]] = []
        self.assy = cq.Assembly(name=number)

    def add(self, shape, name: str, color: tuple, desc: str):
        self.parts.append((name, shape, color, desc))
        self.assy.add(shape, name=name, color=cq.Color(*color))
        return shape

    def compound(self):
        solids = []
        for _, shape, _, _ in self.parts:
            val = shape.val() if hasattr(shape, "val") else shape
            solids.append(val)
        return cq.Compound.makeCompound(solids)

    def bom(self) -> list[tuple[str, int]]:
        counts: dict[str, int] = {}
        for _, _, _, desc in self.parts:
            counts[desc] = counts.get(desc, 0) + 1
        return list(counts.items())


def box(lx, ly, lz, x, y, z):
    return cq.Workplane("XY").box(lx, ly, lz).translate((x, y, z))


def shell_box(lx, ly, lz, x, y, z, wall=4.0):
    """Open-top shell. Outer size is lx × ly × lz, centered on (x, y, z)."""
    wall = min(wall, lx / 4.0, ly / 4.0, lz / 3.0)
    outer = box(lx, ly, lz, 0, 0, 0)
    inner = box(lx - 2 * wall, ly - 2 * wall, lz, 0, 0, wall)
    return outer.cut(inner).translate((x, y, z))


def shell_cyl_z(r, h, x, y, z, wall=5.0):
    """Open-top cylindrical shell, centered on (x, y, z)."""
    wall = min(wall, r / 3.0, h / 3.0)
    outer = cyl_z(r, h, 0, 0, 0)
    inner = cyl_z(max(r - wall, 1.0), h, 0, 0, wall)
    return outer.cut(inner).translate((x, y, z))


def sprocket(radius, face, teeth, x, y, z):
    """Toothed wheel, axle along Y."""
    hub = cyl_y(radius * 0.55, face * 0.7, x, y, z)
    teeth_s = []
    for i in range(teeth):
        tooth = box(radius * 0.46, face, radius * 0.30, x + radius * 0.74, y, z)
        tooth = tooth.rotate((x, y, z), (x, y + 1, z), i * (360.0 / teeth))
        teeth_s.append(tooth)
    return union_all([hub, *teeth_s])


def cyl_x(r, h, x, y, z):
    return cq.Workplane("YZ").circle(r).extrude(h / 2.0, both=True).translate((x, y, z))


def cyl_y(r, h, x, y, z):
    return cq.Workplane("XZ").circle(r).extrude(h / 2.0, both=True).translate((x, y, z))


def cyl_z(r, h, x, y, z):
    return cq.Workplane("XY").circle(r).extrude(h / 2.0, both=True).translate((x, y, z))


def union_all(shapes):
    acc = shapes[0]
    for shape in shapes[1:]:
        acc = acc.union(shape)
    return acc


def cylinder_between(p0, p1, radius):
    p0 = np.asarray(p0, dtype=float)
    p1 = np.asarray(p1, dtype=float)
    vec = p1 - p0
    length = float(np.linalg.norm(vec))
    if length < 1e-6:
        return cyl_z(radius, 1.0, *p0)
    direction = vec / length
    solid = cq.Workplane("XY").circle(radius).extrude(length)
    z_axis = np.array([0.0, 0.0, 1.0])
    axis = np.cross(z_axis, direction)
    axis_n = float(np.linalg.norm(axis))
    if axis_n < 1e-8:
        if direction[2] < 0:
            solid = solid.rotate((0, 0, 0), (1, 0, 0), 180)
    else:
        angle = math.degrees(math.acos(float(np.clip(np.dot(z_axis, direction), -1.0, 1.0))))
        solid = solid.rotate((0, 0, 0), tuple(axis / axis_n), angle)
    return solid.translate(tuple(p0))


def track_belt(length, height, width, thick, x, y, z):
    """Hollow track loop, centered at (x, y, z), rolling along X."""
    end = (length - height) / 2.0
    outer = union_all(
        [
            box(length - height, width, height, x, y, z),
            cyl_y(height / 2.0, width, x - end, y, z),
            cyl_y(height / 2.0, width, x + end, y, z),
        ]
    )
    inner = union_all(
        [
            box(max(length - height - 2.0, 4.0), width + 4.0, height - 2.0 * thick, x, y, z),
            cyl_y(height / 2.0 - thick, width + 4.0, x - end, y, z),
            cyl_y(height / 2.0 - thick, width + 4.0, x + end, y, z),
        ]
    )
    return outer.cut(inner)


def road_wheels(length, height, width, x, y, z, count=4, radius=None):
    radius = radius or height * 0.28
    wheels = []
    span = length - height
    for i in range(count):
        t = -0.5 + (i + 0.5) / count
        wheels.append(cyl_y(radius, width * 0.72, x + t * span, y, z))
    return wheels


def flipper(length, width, thick, pivot, angle_deg):
    """Arm extending in +X from the origin, then rotated about Y and moved to pivot."""
    arm = box(length, width, thick, length / 2.0, 0, 0)
    tip = cyl_y(thick * 0.9, width * 0.92, length - thick, 0, 0)
    part = arm.union(tip)
    part = part.rotate((0, 0, 0), (0, 1, 0), angle_deg)
    return part.translate(pivot)


def mag_wheel_parts(dia, width, x, y, z):
    """Tire, magnet ring, and hub. Axle along Y."""
    tire = cyl_y(dia / 2.0, width, x, y, z)
    ring = cyl_y(dia / 2.0 - 1.5, width * 0.28, x, y, z).cut(
        cyl_y(dia / 2.0 - 7.0, width * 0.28 + 2.0, x, y, z)
    )
    hub = cyl_y(dia * 0.16, width * 0.45, x, y, z)
    return tire, ring, hub


def camera(x, y, z, sx=1.0, forward="x"):
    body = box(34 * sx, 26 * sx, 26 * sx, x, y, z)
    if forward == "x":
        lens = cyl_x(7.5 * sx, 12 * sx, x + 20 * sx, y, z)
    elif forward == "-x":
        lens = cyl_x(7.5 * sx, 12 * sx, x - 20 * sx, y, z)
    else:
        lens = cyl_y(7.5 * sx, 12 * sx, x, y + 20 * sx, z)
    return body, lens


def suction_cup(x, y, z_lip, od=62):
    # Profile in the XZ plane, revolved about the workplane Y axis (global Z).
    profile = (
        cq.Workplane("XZ")
        .moveTo(od / 2.0, 0)
        .lineTo(od * 0.42, 4)
        .lineTo(od * 0.16, 18)
        .lineTo(od * 0.11, 26)
        .lineTo(0.0, 26)
        .lineTo(0.0, 0.0)
        .close()
        .revolve(360)
    )
    return profile.translate((x, y, z_lip))


def pipe_elbow(radius, r_in, r_out, angle=90):
    """Quarter-torus shell. Centerline radius `radius`, tube from r_in to r_out.

    The revolve axis stays on the workplane origin. The tube center is offset,
    so the circle must not be drawn with center(), which would move that axis.
    """
    outer = cq.Workplane("XZ").moveTo(radius, 0).circle(r_out).revolve(angle, (0, 0, 0), (0, 1, 0))
    inner = cq.Workplane("XZ").moveTo(radius, 0).circle(r_in).revolve(angle, (0, 0, 0), (0, 1, 0))
    return outer.cut(inner)


def bbox_of(shape):
    bb = shape.BoundingBox()
    return bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax
