from __future__ import annotations

import concurrent.futures
import math
import os
import shutil
import time
import zipfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


BASE = Path(os.environ.get("SG_OSM_TILES_DIR", Path.home() / "Documents" / "Codex" / "sg-osm-tiles"))
OUT_DIR = BASE / "tableau_tiles" / "normal_tableau_final_buffered"
ZIP_PATH = BASE / "singapore_tiles_sg_tableau_final_buffered.zip"

STYLE_URL = "http://localhost:8080/styles/sg-tableau-world-lowzoom/{z}/{x}/{y}.png"

# Buffered coverage for Tableau Offline Map.
# z0-z6 are full-world tiles. z7-z11 match the wider regional coverage Tableau
# tends to request while panning/zooming into Singapore. z12-z16 keep detail
# around Singapore with enough margin to avoid white edges in Tableau views.
REGIONAL_BOUNDS = (100.19, -1.06, 109.70, 3.17)
SINGAPORE_MID_BOUNDS = (103.18, 0.96, 104.68, 1.67)
SINGAPORE_DETAIL_BOUNDS = (103.45, 1.15, 104.30, 1.62)
ZOOMS = range(0, 17)
WORLD_LOW_ZOOMS = range(0, 7)
WORKERS = int(os.environ.get("TABLEAU_TILE_EXPORT_WORKERS", "4"))
RESUME = os.environ.get("TABLEAU_TILE_EXPORT_RESUME", "1") != "0"


def lonlat_to_tile(lon: float, lat: float, z: int) -> tuple[int, int]:
    lat_rad = math.radians(lat)
    n = 2**z
    x = int((lon + 180.0) / 360.0 * n)
    y = int((1.0 - math.log(math.tan(lat_rad) + 1.0 / math.cos(lat_rad)) / math.pi) / 2.0 * n)
    return x, y


def tiles_for_zoom(z: int) -> list[tuple[int, int, int]]:
    if z in WORLD_LOW_ZOOMS:
        return [(z, x, y) for x in range(2**z) for y in range(2**z)]

    if z <= 11:
        west, south, east, north = REGIONAL_BOUNDS
    elif z == 12:
        west, south, east, north = SINGAPORE_MID_BOUNDS
    else:
        west, south, east, north = SINGAPORE_DETAIL_BOUNDS

    x1, y1 = lonlat_to_tile(west, north, z)
    x2, y2 = lonlat_to_tile(east, south, z)
    x_min, x_max = sorted([x1, x2])
    y_min, y_max = sorted([y1, y2])
    return [(z, x, y) for x in range(x_min, x_max + 1) for y in range(y_min, y_max + 1)]


def fetch_tile(tile: tuple[int, int, int]) -> tuple[tuple[int, int, int], bool, str | None]:
    z, x, y = tile
    path = OUT_DIR / str(z) / str(x) / f"{y}.png"
    if RESUME and path.exists() and path.stat().st_size > 100:
        return tile, True, "skipped"

    path.parent.mkdir(parents=True, exist_ok=True)
    url = STYLE_URL.format(z=z, x=x, y=y)

    last_error = None
    for _ in range(3):
        try:
            with urlopen(url, timeout=20) as response:
                data = response.read()
            if not data:
                last_error = "empty response"
                continue
            path.write_bytes(data)
            return tile, True, None
        except HTTPError as exc:
            last_error = f"HTTP {exc.code}"
        except URLError as exc:
            last_error = str(exc.reason)
        except (TimeoutError, OSError) as exc:
            last_error = "timeout"
            if str(exc):
                last_error = str(exc)
    return tile, False, last_error


def write_zip() -> int:
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()

    count = 0
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("normal/", "")
        for path in sorted(OUT_DIR.rglob("*.png")):
            arcname = Path("normal") / path.relative_to(OUT_DIR)
            zf.write(path, arcname.as_posix())
            count += 1
    return count


def main() -> None:
    if OUT_DIR.exists() and not RESUME:
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    all_tiles = []
    for z in ZOOMS:
        tiles = tiles_for_zoom(z)
        all_tiles.extend(tiles)
        xs = [x for _, x, _ in tiles]
        ys = [y for _, _, y in tiles]
        print(f"Zoom {z}: {len(tiles)} tiles, x {min(xs)}-{max(xs)}, y {min(ys)}-{max(ys)}")

    if RESUME:
        before = len(all_tiles)
        all_tiles = [
            (z, x, y)
            for z, x, y in all_tiles
            if not (OUT_DIR / str(z) / str(x) / f"{y}.png").exists()
            or (OUT_DIR / str(z) / str(x) / f"{y}.png").stat().st_size <= 100
        ]
        print(f"Resume mode: {before - len(all_tiles)} existing tiles, {len(all_tiles)} tiles to fetch")

    started = time.time()
    failures: list[tuple[tuple[int, int, int], str | None]] = []
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as executor:
        futures = [executor.submit(fetch_tile, tile) for tile in all_tiles]
        for future in concurrent.futures.as_completed(futures):
            tile, ok, reason = future.result()
            done += 1
            if not ok:
                failures.append((tile, reason))
            if done % 500 == 0 or done == len(all_tiles):
                print(f"Fetched {done}/{len(all_tiles)} tiles")

    if failures:
        print("Failures:")
        for (z, x, y), reason in failures[:50]:
            print(f"  {z}/{x}/{y}: {reason}")
        raise SystemExit(f"Export failed for {len(failures)} tiles")

    zip_count = write_zip()
    elapsed = time.time() - started
    print(f"Exported folder: {OUT_DIR}")
    print(f"Wrote zip: {ZIP_PATH}")
    print(f"Tile entries: {zip_count}")
    print(f"Elapsed: {elapsed:.1f}s")


if __name__ == "__main__":
    main()
