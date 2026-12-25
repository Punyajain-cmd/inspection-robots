"""Write a FreeCAD document for every machine.

Each component becomes its own PartDesign body, so a body can take sketches,
pads, pockets, and fillets. The drawing page is linked to the assembly and
updates when the document is recomputed.

Run with FreeCAD's console, not the CadQuery environment:

    freecadcmd to_freecad.py
"""

from __future__ import annotations

import json
import os
import sys
import traceback

import FreeCAD as App
import Import

ROOT = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.join(ROOT, "out", "step")
OUT = os.path.join(ROOT, "out", "freecad")
MANIFEST = os.path.join(ROOT, "out", "manifest.json")
TEMPLATE = r"C:\Program Files\FreeCAD 1.0\data\Mod\TechDraw\Templates\A3_Landscape_ISO5457_minimal.svg"

SCALES = (
    (2.0, "2:1"),
    (1.0, "1:1"),
    (0.5, "1:2"),
    (0.2, "1:5"),
    (0.1, "1:10"),
    (0.05, "1:20"),
    (0.02, "1:50"),
)


def sheet_scale(span: float) -> tuple[float, str]:
    for value, label in SCALES:
        if span * value <= 145.0:
            return value, label
    return 0.02, "1:50"


def _set_field(template, name: str, value: str) -> None:
    try:
        template.setEditFieldContent(name, value)
    except Exception:
        pass


def _hide(obj) -> None:
    view = getattr(obj, "ViewObject", None)
    if view is not None:
        try:
            view.Visibility = False
        except Exception:
            pass


def _color_from(src, dst) -> None:
    src_view = getattr(src, "ViewObject", None)
    dst_view = getattr(dst, "ViewObject", None)
    if src_view is None or dst_view is None:
        return
    try:
        dst_view.ShapeColor = src_view.ShapeColor
        dst_view.Transparency = src_view.Transparency
    except Exception:
        pass


def convert(stem: str, info: dict) -> None:
    step_path = os.path.join(STEP, stem + ".step")
    doc = App.newDocument("Robot")
    Import.insert(step_path, doc.Name)
    doc.recompute()

    assemblies = [obj for obj in doc.Objects if obj.TypeId == "App::Part"]
    if not assemblies:
        raise RuntimeError(f"{stem}: STEP import produced no assembly")
    # A compound component imports as its own assembly. The root is the largest one.
    assembly = max(assemblies, key=lambda obj: len(getattr(obj, "Group", [])))
    assembly.Label = info.get("title", stem)

    features = [obj for obj in doc.Objects if obj.TypeId == "Part::Feature"]
    for feature in features:
        label = feature.Label
        body = doc.addObject("PartDesign::Body", "Body")
        feature.Label = label + " base"
        body.Label = label
        body.BaseFeature = feature
        _color_from(feature, body)
        _hide(feature)
    # One body per solid, directly under the root assembly.
    assembly.Group = [obj for obj in doc.Objects if obj.TypeId == "PartDesign::Body"]
    for nested in assemblies:
        if nested is assembly:
            continue
        nested.Group = []
        try:
            doc.removeObject(nested.Name)
        except Exception:
            pass
    doc.recompute()

    page = doc.addObject("TechDraw::DrawPage", "Drawing")
    page.Label = "Drawing"
    template = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
    template.Template = TEMPLATE
    page.Template = template

    span = max(
        assembly.Shape.BoundBox.XLength,
        assembly.Shape.BoundBox.YLength,
        assembly.Shape.BoundBox.ZLength,
    )
    scale, scale_label = sheet_scale(span)
    _set_field(template, "title", info.get("title", stem))
    _set_field(template, "identification_number", info.get("number", ""))
    _set_field(template, "document_type", "Design assembly")
    _set_field(template, "revision_index", "A")
    _set_field(template, "date_of_issue", "2026-12-15")
    _set_field(template, "scale", scale_label)
    _set_field(template, "part_material", "Per body")
    _set_field(template, "general_tolerances", "Design layout. Not for manufacture.")
    _set_field(template, "creator", "Editable FreeCAD assembly")
    _set_field(template, "legal_owner_1", "Each component is its own body.")
    _set_field(template, "legal_owner_2", "Edit a body: sketch, pad, pocket, fillet.")
    _set_field(template, "legal_owner_3", "Recompute to refresh this drawing.")
    _set_field(template, "legal_owner_4", "Millimetres. First-angle projection.")

    group = doc.addObject("TechDraw::DrawProjGroup", "Views")
    page.addView(group)
    group.Source = [assembly]
    try:
        group.ProjectionType = "First Angle"
    except Exception:
        pass
    for prop, value in (("ScaleType", "Custom"), ("Scale", scale)):
        try:
            setattr(group, prop, value)
        except Exception:
            pass
    group.addProjection("Front")
    group.Anchor.Direction = App.Vector(0, -1, 0)
    group.Anchor.XDirection = App.Vector(1, 0, 0)
    group.Anchor.recompute()
    group.addProjection("Top")
    group.addProjection("Right")
    doc.recompute()
    for view in group.Views:
        try:
            view.autoPosition()
        except Exception:
            pass
    doc.recompute()

    doc.Comment = (
        "Editable design assembly. Each component is a PartDesign body inside the "
        "assembly. Add sketches and features to a body. The Drawing page stays "
        "linked to the assembly and refreshes on recompute. Units are millimetres."
    )
    doc.saveAs(os.path.join(OUT, stem + ".FCStd"))
    App.closeDocument(doc.Name)
    print(f"SAVED {stem}  bodies={len(features)}  scale={scale_label}", flush=True)


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    with open(MANIFEST, encoding="utf-8") as handle:
        rows = json.load(handle)["sheets"]
    wanted = [arg for arg in sys.argv[1:] if arg.startswith("IR-") or arg.startswith("MF-")]
    if wanted:
        rows = [row for row in rows if row["file"] in wanted]
    failures = []
    for row in rows:
        try:
            convert(row["file"], row)
        except Exception:
            failures.append(row["file"])
            traceback.print_exc()
    print(f"Done {len(rows) - len(failures)} documents, {len(failures)} failures.")
    if failures:
        print("Failed:", ", ".join(failures))
        sys.exit(1)


main()
