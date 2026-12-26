"""Refresh the complete delivery archive from the current project files."""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEST = Path(r"D:\Inspection-Robots-Complete")
ZIP_D = Path(r"D:\Inspection-Robots-Complete.zip")
ZIP_DL = Path(r"C:\Users\Advait\Downloads\Inspection-Robots-Complete.zip")

SKIP_DIR_NAMES = {".venv", "__pycache__", ".git", "tmp"}
SKIP_SUFFIXES = {".FCBak", ".pyc", ".FCStd1"}
SKIP_NAMES = {
    "Inspection-Robots-Package.zip",
    "Inspection-Robots-Complete.zip",
    ".DS_Store",
    "Thumbs.db",
}


def wanted(path: Path) -> bool:
    if any(part in SKIP_DIR_NAMES for part in path.parts):
        return False
    if path.suffix in SKIP_SUFFIXES or path.name in SKIP_NAMES:
        return False
    return True


def copy_tree() -> None:
    if DEST.exists():
        shutil.rmtree(DEST)
    DEST.mkdir(parents=True)

    for src in ROOT.rglob("*"):
        if not src.is_file() or not wanted(src):
            continue
        rel = src.relative_to(ROOT)
        target = DEST / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)


def write_zip(zip_path: Path) -> None:
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for src in DEST.rglob("*"):
            if src.is_file():
                zf.write(src, src.relative_to(DEST.parent))
    print(zip_path, zip_path.stat().st_size)


def main() -> None:
    copy_tree()
    count = sum(1 for p in DEST.rglob("*") if p.is_file())
    print("files", count)
    write_zip(ZIP_D)
    shutil.copy2(ZIP_D, ZIP_DL)
    print(ZIP_DL, ZIP_DL.stat().st_size)


if __name__ == "__main__":
    main()
