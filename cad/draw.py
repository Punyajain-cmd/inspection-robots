"""First-angle layout sheets from the solids. Units on the sheet are millimetres."""

from __future__ import annotations

import io
from pathlib import Path

import cadquery as cq
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Polygon
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt

PAGE_W = 420.0
PAGE_H = 297.0
SCALES = (
    (2.0, "2:1"),
    (1.0, "1:1"),
    (0.5, "1:2"),
    (0.2, "1:5"),
    (0.1, "1:10"),
    (0.05, "1:20"),
    (0.02, "1:50"),
)


def _edge_points(edge):
    sampled = edge.sample(24)
    pts = sampled[0] if isinstance(sampled, tuple) else sampled
    return [(p.x, p.y, p.z) for p in pts]


def _polylines_from_occ(occ_shape):
    if occ_shape is None:
        return []
    try:
        if occ_shape.IsNull():
            return []
    except Exception:
        return []
    shape = cq.Shape.cast(occ_shape)
    lines = []
    for edge in shape.Edges():
        pts = _edge_points(edge)
        if len(pts) >= 2:
            lines.append([(p[0], p[1]) for p in pts])
    return lines


def _hlr(shape, view_z, view_x):
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    ax = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*view_z), gp_Dir(*view_x))
    algo.Projector(HLRAlgo_Projector(ax))
    algo.Update()
    algo.Hide()
    hlr = HLRBRep_HLRToShape(algo)
    visible, hidden = [], []
    for getter in (hlr.VCompound, hlr.OutLineVCompound, hlr.Rg1LineVCompound):
        visible.extend(_polylines_from_occ(getter()))
    for getter in (hlr.HCompound, hlr.OutLineHCompound, hlr.Rg1LineHCompound):
        hidden.extend(_polylines_from_occ(getter()))
    return visible, hidden


def _project_wire(shape, x_axis, up):
    lines = []
    xa = np.array(x_axis, dtype=float)
    ua = np.array(up, dtype=float)
    for edge in shape.Edges():
        raw = _edge_points(edge)
        if len(raw) < 2:
            continue
        pts = []
        for x, y, z in raw:
            p = np.array([x, y, z])
            pts.append((float(np.dot(p, xa)), float(np.dot(p, ua))))
        lines.append(pts)
    return lines, []


def view_lines(shape, kind):
    """Return (visible, hidden) polylines in model millimetres, x right, y up."""
    if kind == "front":
        # Viewer at +Y. Up is +Z, right is +X.
        view_z, view_x, up = (0, 1, 0), (1, 0, 0), (0, 0, 1)
    elif kind == "top":
        # Viewer at +Z. Up on the sheet is -Y so the front of the object sits
        # against the front view in first-angle placement.
        view_z, view_x, up = (0, 0, 1), (1, 0, 0), (0, -1, 0)
    elif kind == "right":
        # Viewer at +X. Up is +Z. Right on this sheet is +Y (the front).
        view_z, view_x, up = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    else:
        raise ValueError(kind)
    try:
        visible, hidden = _hlr(shape, view_z, view_x)
        if not visible:
            raise RuntimeError("empty HLR")
        # HLR Y follows the projector. Flip if the projector's Y is not `up`.
        # OCC sets Y = Z × X. Compare with the requested up vector.
        z = np.array(view_z, dtype=float)
        x = np.array(view_x, dtype=float)
        y_occ = np.cross(z, x)
        if np.dot(y_occ, np.array(up, dtype=float)) < 0:
            visible = [[(u, -v) for u, v in line] for line in visible]
            hidden = [[(u, -v) for u, v in line] for line in hidden]
        return visible, hidden
    except Exception:
        return _project_wire(shape, view_x, up)


def _bounds(lines):
    xs, ys = [], []
    for line in lines:
        for u, v in line:
            xs.append(u)
            ys.append(v)
    if not xs:
        return 0, 0, 1, 1
    return min(xs), min(ys), max(xs), max(ys)


def _draw_lines(ax, lines, origin, scale, style):
    ox, oy = origin
    for line in lines:
        if len(line) < 2:
            continue
        xs = [ox + (u * scale) for u, _ in line]
        ys = [oy + (v * scale) for _, v in line]
        ax.plot(xs, ys, **style)


def _dim_h(ax, x1, x2, y, text):
    ax.annotate(
        "",
        xy=(x2, y),
        xytext=(x1, y),
        arrowprops=dict(arrowstyle="<->", color="black", lw=0.6),
    )
    ax.plot([x1, x1], [y - 1.5, y + 1.5], color="black", lw=0.4)
    ax.plot([x2, x2], [y - 1.5, y + 1.5], color="black", lw=0.4)
    ax.text((x1 + x2) / 2, y + 1.3, text, ha="center", va="bottom", fontsize=7, color="black")


def _dim_v(ax, y1, y2, x, text):
    ax.annotate(
        "",
        xy=(x, y2),
        xytext=(x, y1),
        arrowprops=dict(arrowstyle="<->", color="black", lw=0.6),
    )
    ax.plot([x - 1.5, x + 1.5], [y1, y1], color="black", lw=0.4)
    ax.plot([x - 1.5, x + 1.5], [y2, y2], color="black", lw=0.4)
    ax.text(x - 1.4, (y1 + y2) / 2, text, ha="right", va="center", fontsize=7, rotation=90, color="black")


def _iso(model):
    fig = plt.figure(figsize=(3.4, 3.4), dpi=120)
    ax = fig.add_subplot(111, projection="3d")
    light = np.array([0.3, 0.45, 0.84])
    light = light / np.linalg.norm(light)
    all_pts = []
    for _, shape, color, _ in model.parts:
        val = shape.val() if hasattr(shape, "val") else shape
        verts, tris = val.tessellate(1.2)
        if not tris:
            continue
        faces = []
        shades = []
        for a, b, c in tris:
            p0 = np.array([verts[a].x, verts[a].y, verts[a].z])
            p1 = np.array([verts[b].x, verts[b].y, verts[b].z])
            p2 = np.array([verts[c].x, verts[c].y, verts[c].z])
            n = np.cross(p1 - p0, p2 - p0)
            nn = np.linalg.norm(n)
            if nn < 1e-9:
                continue
            n = n / nn
            lam = max(0.28, float(np.dot(n, light)))
            shades.append((*tuple(min(1.0, ch * lam) for ch in color), 1.0))
            faces.append([p0, p1, p2])
            all_pts.extend((p0, p1, p2))
        if faces:
            from mpl_toolkits.mplot3d.art3d import Poly3DCollection

            ax.add_collection3d(Poly3DCollection(faces, facecolors=shades, edgecolors="none", linewidths=0))
    if all_pts:
        pts = np.vstack(all_pts)
        mid = pts.mean(axis=0)
        r = max(np.max(pts, axis=0) - np.min(pts, axis=0)) * 0.62
        r = max(r, 1)
        ax.set_xlim(mid[0] - r, mid[0] + r)
        ax.set_ylim(mid[1] - r, mid[1] + r)
        ax.set_zlim(mid[2] - r, mid[2] + r)
    ax.view_init(elev=22, azim=-58)
    ax.set_axis_off()
    try:
        ax.set_box_aspect((1, 1, 1))
    except Exception:
        pass
    fig.subplots_adjust(0, 0, 1, 1)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return plt.imread(buf)


def _projection_symbol(ax, x, y):
    # First-angle truncated-cone symbol, drawn small.
    ax.add_patch(Polygon([[x, y + 8], [x + 14, y + 8], [x + 11, y], [x + 3, y]], closed=True, fill=False, lw=0.6))
    ax.add_patch(plt.Circle((x + 7, y - 6), 4.2, fill=False, lw=0.6))
    ax.text(x + 18, y + 1, "FIRST ANGLE", fontsize=6, va="center")


def choose_scale(length, width, height):
    notes_w, title_h, margin, gap = 86, 46, 10, 26
    avail_w = PAGE_W - 2 * margin - notes_w
    avail_h = PAGE_H - 2 * margin - title_h
    for scale, label in SCALES:
        total_w = width * scale + gap + length * scale
        total_h = height * scale + gap + width * scale
        if total_w <= avail_w and total_h <= avail_h:
            return scale, label
    return SCALES[-1]


def render_sheet(model, pdf_path: Path, dxf_path: Path, png_path: Path | None = None):
    compound = model.compound()
    bb = compound.BoundingBox()
    length = max(bb.xmax - bb.xmin, 1)
    width = max(bb.ymax - bb.ymin, 1)
    height = max(bb.zmax - bb.zmin, 1)
    scale, scale_label = choose_scale(length, width, height)

    views = {}
    for kind in ("front", "top", "right"):
        views[kind] = view_lines(compound, kind)

    notes_w, title_h, margin, gap = 86, 46, 10, 26
    avail_w = PAGE_W - 2 * margin - notes_w
    avail_h = PAGE_H - 2 * margin - title_h
    front_w, front_h = length * scale, height * scale
    top_h = width * scale
    side_w = width * scale
    total_w = side_w + gap + front_w
    total_h = front_h + gap + top_h
    ox = margin + (avail_w - total_w) / 2
    oy = margin + title_h + (avail_h - total_h) / 2
    # Rectangles store the paper position of the view's minimum u,v.
    rects = {
        "top": (ox + side_w + gap, oy),
        "front": (ox + side_w + gap, oy + top_h + gap),
        "right": (ox, oy + top_h + gap),
    }

    fig = plt.figure(figsize=(PAGE_W / 25.4, PAGE_H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, PAGE_W)
    ax.set_ylim(0, PAGE_H)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((6, 6), PAGE_W - 12, PAGE_H - 12, boxstyle="square,pad=0", fill=False, lw=1.0))
    ax.add_patch(FancyBboxPatch((6, 6), PAGE_W - 12, title_h, boxstyle="square,pad=0", fill=False, lw=0.6))
    ax.plot([PAGE_W - notes_w - 6, PAGE_W - notes_w - 6], [6, PAGE_H - 6], color="black", lw=0.6)

    vis_style = dict(color="black", lw=0.7, solid_capstyle="round")
    hid_style = dict(color="#555555", lw=0.35, linestyle=(0, (2, 2)))

    dxf_lines = []
    for kind, (visible, hidden) in views.items():
        both = visible + hidden
        umin, vmin, umax, vmax = _bounds(both)
        cu, cv = (umin + umax) / 2, (vmin + vmax) / 2
        paper = rects[kind]
        # Center the projected geometry in the rectangle reserved from the 3D bbox.
        if kind == "front":
            rect_c = (paper[0] + front_w / 2, paper[1] + front_h / 2)
        elif kind == "top":
            rect_c = (paper[0] + front_w / 2, paper[1] + top_h / 2)
        else:
            rect_c = (paper[0] + side_w / 2, paper[1] + front_h / 2)
        origin_shift = (rect_c[0] - cu * scale, rect_c[1] - cv * scale)
        _draw_lines(ax, hidden, origin_shift, scale, hid_style)
        _draw_lines(ax, visible, origin_shift, scale, vis_style)
        dxf_lines.append((kind, visible, hidden, origin_shift, scale))

    # Overall dimensions from the solid, parked outside the front and top views.
    fx, fy = rects["front"]
    tx, ty = rects["top"]
    _dim_h(ax, fx, fx + front_w, fy - 8, f"{length:.0f}")
    _dim_v(ax, fy, fy + front_h, fx + front_w + 8, f"{height:.0f}")
    _dim_h(ax, tx, tx + front_w, ty - 8, f"{length:.0f}")
    _dim_v(ax, ty, ty + top_h, tx - 8, f"{width:.0f}")

    labels = {
        "front": (fx + front_w / 2, fy + front_h + 3, "FRONT"),
        "top": (tx + front_w / 2, ty + top_h + 3, "TOP"),
        "right": (rects["right"][0] + side_w / 2, rects["right"][1] + front_h + 3, "RIGHT SIDE"),
    }
    for x, y, text in labels.values():
        ax.text(x, y, text, ha="center", va="bottom", fontsize=7)

    # Title block
    ax.text(12, 38, model.number, fontsize=11, fontweight="bold", va="center")
    ax.text(40, 38, model.title, fontsize=10, va="center")
    ax.text(12, 26, "Confined-infrastructure inspection robots", fontsize=7, va="center")
    ax.text(12, 16, "DESIGN LAYOUT  ·  NOT FOR MANUFACTURE", fontsize=7, va="center")
    ax.text(230, 38, f"Scale {scale_label}", fontsize=8, va="center")
    ax.text(230, 26, "Units: mm", fontsize=7, va="center")
    ax.text(230, 16, "Rev F    2026-12-28", fontsize=7, va="center")
    ax.text(300, 38, "Sheet 1 of 1", fontsize=7, va="center")
    _projection_symbol(ax, 300, 18)

    # Notes column
    nx = PAGE_W - notes_w
    ax.text(nx, PAGE_H - 16, "PICTORIAL", fontsize=7)
    try:
        img = _iso(model)
        if png_path is not None:
            pictorial = Path(png_path).parent.parent / "pictorial"
            pictorial.mkdir(parents=True, exist_ok=True)
            plt.imsave(pictorial / Path(png_path).name, img)
        ax_iso = fig.add_axes([0.812, 0.78, 0.165, 0.14])
        ax_iso.imshow(img)
        ax_iso.axis("off")
    except Exception:
        ax.text(nx, PAGE_H - 30, "(pictorial unavailable)", fontsize=6)

    import textwrap

    y = 228
    ax.text(nx, y, "DESIGN DATA", fontsize=7, fontweight="bold", va="top")
    y -= 8
    spec_rows = [("Measured solid", f"{length:.0f} x {width:.0f} x {height:.0f} mm")]
    for key, val in model.spec_rows:
        label = "Written target" if key == "Envelope" else key
        spec_rows.append((label, val))
    for key, val in spec_rows:
        lines = textwrap.wrap(f"{key}:  {val}", width=38)
        for line in lines:
            ax.text(nx, y, line, fontsize=5.2, va="top")
            y -= 5.4
        y -= 1.2
    y -= 2
    ax.text(nx, y, "NOTES", fontsize=7, fontweight="bold", va="top")
    y -= 7.5
    note_lines = []
    for i, note in enumerate(model.notes, start=1):
        note_lines.extend(textwrap.wrap(f"{i}  {note}", width=40))
        note_lines.append("")
    if note_lines and note_lines[-1] == "":
        note_lines.pop()
    floor = 52
    leading = 5.0
    size = 4.8
    if note_lines:
        leading = min(5.0, max(3.6, (y - floor) / len(note_lines)))
        size = 4.8 if leading >= 4.4 else 4.4
    for line in note_lines:
        if line:
            ax.text(nx, y, line, fontsize=size, va="top")
        y -= leading

    fig.savefig(pdf_path, dpi=140)
    if png_path is not None:
        fig.savefig(png_path, dpi=100)
    plt.close(fig)
    _write_dxf(dxf_path, model, dxf_lines, scale_label, length, width, height)
    return {
        "length": round(length, 1),
        "width": round(width, 1),
        "height": round(height, 1),
        "scale": scale_label,
    }


def _write_dxf(path: Path, model, views, scale_label, length, width, height):
    # 1:1 model-space projections, first-angle, gap 80 mm.
    gap = 80
    # Place using the same paper origins but divided by scale so the DXF is true size.
    lines_out = []
    texts = [
        (0, -40, 8, f"{model.number}  {model.title}"),
        (0, -52, 5, f"FIRST ANGLE  {scale_label} on the PDF  ·  this DXF is 1:1 model mm"),
        (0, -64, 4, f"Envelope of this solid: {length:.0f} x {width:.0f} x {height:.0f} mm"),
        (0, -74, 4, "DESIGN LAYOUT — NOT FOR MANUFACTURE"),
    ]
    for kind, visible, hidden, origin, scale in views:
        # origin was in paper mm. Convert back toward a 1:1 layout by undoing scale
        # and re-spacing. Use origin/scale.
        ox, oy = origin[0] / scale, origin[1] / scale
        for layer, group in (("VISIBLE", visible), ("HIDDEN", hidden)):
            for line in group:
                for (u1, v1), (u2, v2) in zip(line, line[1:]):
                    lines_out.append((layer, ox + u1, oy + v1, ox + u2, oy + v2))
        texts.append((ox, oy - 15, 6, kind.upper()))

    out = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for layer, x1, y1, x2, y2 in lines_out:
        out += [
            "0", "LINE", "8", layer, "10", f"{x1:.3f}", "20", f"{y1:.3f}", "30", "0",
            "11", f"{x2:.3f}", "21", f"{y2:.3f}", "31", "0",
        ]
    for x, y, h, text in texts:
        safe = text.replace("\n", " ")
        out += ["0", "TEXT", "8", "TEXT", "10", f"{x:.3f}", "20", f"{y:.3f}", "30", "0", "40", str(h), "1", safe]
    out += ["0", "ENDSEC", "0", "EOF"]
    path.write_text("\n".join(out), encoding="utf-8")


def render_index(rows, pdf_path: Path):
    from matplotlib.backends.backend_pdf import PdfPages

    per_page = 30
    pages = [rows[i : i + per_page] for i in range(0, len(rows), per_page)] or [[]]
    headers = ["Drawing", "Solid envelope (mm)", "Sheet scale", "File"]
    xs = [16, 150, 270, 310]
    with PdfPages(pdf_path) as pdf:
        for n, chunk in enumerate(pages, start=1):
            fig = plt.figure(figsize=(PAGE_W / 25.4, PAGE_H / 25.4))
            ax = fig.add_axes([0, 0, 1, 1])
            ax.set_xlim(0, PAGE_W)
            ax.set_ylim(0, PAGE_H)
            ax.axis("off")
            ax.add_patch(FancyBboxPatch((6, 6), PAGE_W - 12, PAGE_H - 12, boxstyle="square,pad=0", fill=False, lw=1.0))
            ax.text(16, 276, "IR-00", fontsize=12, fontweight="bold")
            ax.text(50, 276, "Drawing index — design layouts", fontsize=12)
            ax.text(PAGE_W - 16, 276, f"Page {n} of {len(pages)}", fontsize=8, ha="right")
            ax.text(
                16,
                262,
                f"{len(rows)} parametric layout models. Revision F, 28 Dec 2026. First-angle projection, millimetres.",
                fontsize=8,
            )
            ax.text(
                16,
                252,
                "IR robots, FS field support, TR test rigs, MF shop machines. Design assemblies, not shop drawings.",
                fontsize=8,
            )
            for x, h in zip(xs, headers):
                ax.text(x, 236, h, fontsize=8, fontweight="bold")
            y = 224
            for row in chunk:
                ax.text(xs[0], y, row["number"] + "  " + row["title"], fontsize=5.6)
                ax.text(xs[1], y, f"{row['length']:.0f} × {row['width']:.0f} × {row['height']:.0f}", fontsize=5.6)
                ax.text(xs[2], y, row["scale"], fontsize=5.6)
                ax.text(xs[3], y, row["file"], fontsize=5.4)
                y -= 6.6
            pdf.savefig(fig, dpi=140)
            plt.close(fig)


