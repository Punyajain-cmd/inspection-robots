"""Write web/data.js from the CAD manifest, the layout builders, and the fleet catalog."""

from __future__ import annotations

import base64
import io
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "cad"))
sys.path.insert(0, str(ROOT / "software"))

from build_all import BUILDERS  # noqa: E402
from inspectkit.fleet import FLEET  # noqa: E402
from inspectkit.planner import SUPPORT_NAMES  # noqa: E402
from inspectkit.records import DEFECT_CODES  # noqa: E402

OUT = ROOT / "cad" / "out"


def is_new(number: str) -> bool:
    prefix, n = number.split("-")
    n = int(n)
    return prefix in ("FS", "TR") or (prefix == "IR" and n >= 23) or (prefix == "MF" and n >= 7)


def thumb(path: Path) -> str:
    img = Image.open(path).convert("RGB")
    box = ImageChops.difference(img, Image.new("RGB", img.size, "white")).getbbox()
    if box:
        img = img.crop(box)
    img.thumbnail((300, 225))
    canvas = Image.new("RGB", (320, 240), "white")
    canvas.paste(img, ((320 - img.width) // 2, (240 - img.height) // 2))
    buf = io.BytesIO()
    canvas.save(buf, "WEBP", quality=80)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def main() -> None:
    manifest = {r["file"]: r for r in json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))["sheets"]}
    sheets = []
    for stem, builder in BUILDERS:
        row = manifest[stem]
        model = builder()
        sheets.append({
            "file": stem,
            "number": row["number"],
            "title": row["title"],
            "l": round(row["length"]),
            "w": round(row["width"]),
            "h": round(row["height"]),
            "scale": row["scale"],
            "spec": [["Written target" if k == "Envelope" else k, v] for k, v in model.spec_rows],
            "notes": model.notes,
            "isNew": is_new(row["number"]),
            "img": thumb(OUT / "pictorial" / f"{stem}.png"),
        })
    data = {"sheets": sheets, "fleet": [r.to_dict() for r in FLEET], "support": SUPPORT_NAMES, "codes": DEFECT_CODES}
    (HERE / "data.js").write_text("window.STUDY = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(HERE / "data.js", (HERE / "data.js").stat().st_size)


if __name__ == "__main__":
    main()
