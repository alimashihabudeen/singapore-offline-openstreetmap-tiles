from __future__ import annotations

import shutil
import os
import zipfile
from pathlib import Path


BASE = Path(os.environ.get("SG_OSM_TILES_DIR", Path.home() / "sg-osm-tiles"))
SG_SOURCE = BASE / "tableau_tiles" / "normal_enhanced"
WORLD_ZIP = BASE / "tableau-low-zoom-world-tiles" / "world_low_zoom_tiles_z0_z6_xyz.zip"
MERGED_DIR = BASE / "tableau_tiles" / "normal_enhanced_world_z0_z6"
MERGED_ZIP = BASE / "singapore_tiles_sg_tableau_world_z0_z6.zip"


def copy_singapore_tiles() -> int:
    count = 0
    for src in SG_SOURCE.rglob("*.png"):
        rel = src.relative_to(SG_SOURCE)
        if rel.parts[0] in {"0", "1", "2", "3", "4", "5", "6"}:
            continue
        dest = MERGED_DIR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        count += 1
    return count


def extract_world_tiles() -> int:
    count = 0
    with zipfile.ZipFile(WORLD_ZIP) as zf:
        for info in zf.infolist():
            if info.is_dir() or not info.filename.endswith(".png"):
                continue
            z = info.filename.split("/", 1)[0]
            if z not in {"0", "1", "2", "3", "4", "5", "6"}:
                continue
            dest = MERGED_DIR / info.filename
            dest.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, dest.open("wb") as out:
                shutil.copyfileobj(src, out)
            count += 1
    return count


def write_zip() -> int:
    if MERGED_ZIP.exists():
        MERGED_ZIP.unlink()
    count = 0
    with zipfile.ZipFile(MERGED_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("normal/", "")
        for path in sorted(MERGED_DIR.rglob("*.png")):
            arcname = Path("normal") / path.relative_to(MERGED_DIR)
            zf.write(path, arcname.as_posix())
            count += 1
    return count


def count_by_zoom(root: Path) -> list[tuple[int, int]]:
    result = []
    for zdir in sorted((p for p in root.iterdir() if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name)):
        result.append((int(zdir.name), sum(1 for _ in zdir.rglob("*.png"))))
    return result


def main() -> None:
    if not SG_SOURCE.exists():
        raise SystemExit(f"Missing Singapore source folder: {SG_SOURCE}")
    if not WORLD_ZIP.exists():
        raise SystemExit(f"Missing world low zoom zip: {WORLD_ZIP}")
    if MERGED_DIR.exists():
        shutil.rmtree(MERGED_DIR)
    MERGED_DIR.mkdir(parents=True)
    sg_count = copy_singapore_tiles()
    world_count = extract_world_tiles()
    zip_count = write_zip()

    print(f"Singapore high/detail tiles copied: {sg_count}")
    print(f"World low zoom tiles copied: {world_count}")
    print(f"Merged directory: {MERGED_DIR}")
    print(f"Merged zip: {MERGED_ZIP}")
    print(f"Merged zip tile entries: {zip_count}")
    print("Counts by zoom:")
    for zoom, count in count_by_zoom(MERGED_DIR):
        print(f"  {zoom}: {count}")


if __name__ == "__main__":
    main()
