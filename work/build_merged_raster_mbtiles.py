from __future__ import annotations

import json
import math
import os
import sqlite3
from pathlib import Path


BASE = Path(os.environ.get("SG_OSM_TILES_DIR", Path.home() / "sg-osm-tiles"))
TILE_ROOT = BASE / "tableau_tiles" / "normal_enhanced_world_z0_z6"
MBTILES = BASE / "singapore_tiles_sg_tableau_world_z0_z6.mbtiles"
STYLE_DIR = BASE / "styles" / "merged-tableau-raster"
STYLE_JSON = STYLE_DIR / "style.json"
CONFIG_JSON = BASE / "config-merged.json"


def tile_bounds(x: int, y: int, z: int) -> tuple[float, float, float, float]:
    n = 2**z

    def y_to_lat(tile_y: int) -> float:
        return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * tile_y / n))))

    west = x / n * 360.0 - 180.0
    east = (x + 1) / n * 360.0 - 180.0
    north = y_to_lat(y)
    south = y_to_lat(y + 1)
    return west, south, east, north


def collect_tiles() -> list[tuple[int, int, int, Path]]:
    tiles = []
    for path in TILE_ROOT.rglob("*.png"):
        rel = path.relative_to(TILE_ROOT)
        if len(rel.parts) != 3:
            continue
        z, x, y_file = rel.parts
        if not (z.isdigit() and x.isdigit() and y_file.endswith(".png")):
            continue
        y = y_file[:-4]
        if not y.isdigit():
            continue
        tiles.append((int(z), int(x), int(y), path))
    return sorted(tiles)


def build_mbtiles(tiles: list[tuple[int, int, int, Path]]) -> None:
    if MBTILES.exists():
        MBTILES.unlink()

    conn = sqlite3.connect(MBTILES)
    try:
        conn.execute("PRAGMA synchronous=OFF")
        conn.execute("PRAGMA journal_mode=MEMORY")
        conn.execute("CREATE TABLE metadata (name TEXT, value TEXT)")
        conn.execute(
            "CREATE TABLE tiles (zoom_level INTEGER, tile_column INTEGER, tile_row INTEGER, tile_data BLOB)"
        )
        conn.execute(
            "CREATE UNIQUE INDEX tile_index ON tiles (zoom_level, tile_column, tile_row)"
        )

        min_zoom = min(z for z, _, _, _ in tiles)
        max_zoom = max(z for z, _, _, _ in tiles)
        west, south, east, north = 180.0, 85.0511, -180.0, -85.0511
        for z, x, y, _ in tiles:
            bw, bs, be, bn = tile_bounds(x, y, z)
            west, south, east, north = min(west, bw), min(south, bs), max(east, be), max(north, bn)

        metadata = {
            "name": "Singapore Tableau merged raster z0-z16",
            "type": "baselayer",
            "version": "1.0",
            "description": "World low-zoom tiles z0-z6 merged with Singapore enhanced raster tiles z7-z16",
            "format": "png",
            "minzoom": str(min_zoom),
            "maxzoom": str(max_zoom),
            "bounds": f"{west},{south},{east},{north}",
            "center": "103.8198,1.3521,10",
        }
        conn.executemany("INSERT INTO metadata (name, value) VALUES (?, ?)", metadata.items())

        rows = []
        for z, x, y, path in tiles:
            # MBTiles stores TMS tile_row. The source folder is XYZ.
            tile_row = (2**z - 1) - y
            rows.append((z, x, tile_row, path.read_bytes()))
            if len(rows) >= 500:
                conn.executemany(
                    "INSERT INTO tiles (zoom_level, tile_column, tile_row, tile_data) VALUES (?, ?, ?, ?)",
                    rows,
                )
                rows.clear()
        if rows:
            conn.executemany(
                "INSERT INTO tiles (zoom_level, tile_column, tile_row, tile_data) VALUES (?, ?, ?, ?)",
                rows,
            )
        conn.commit()
    finally:
        conn.close()


def write_tileserver_files() -> None:
    STYLE_DIR.mkdir(parents=True, exist_ok=True)
    STYLE_JSON.write_text(
        json.dumps(
            {
                "version": 8,
                "name": "Merged Tableau Raster",
                "sources": {
                    "merged": {
                        "type": "raster",
                        "tiles": ["http://localhost:8080/data/merged/{z}/{x}/{y}.png"],
                        "tileSize": 256,
                        "minzoom": 0,
                        "maxzoom": 16,
                    }
                },
                "layers": [
                    {
                        "id": "merged-raster",
                        "type": "raster",
                        "source": "merged",
                        "paint": {"raster-opacity": 1},
                    }
                ],
            },
            indent=2,
        )
        + "\n"
    )

    CONFIG_JSON.write_text(
        json.dumps(
            {
                "options": {
                    "paths": {
                        "root": "/data",
                        "fonts": "/data/fonts",
                        "styles": "/data/styles",
                        "mbtiles": "/data",
                    }
                },
                "data": {"merged": {"mbtiles": "singapore_tiles_sg_tableau_world_z0_z6.mbtiles"}},
                "styles": {
                    "merged-tableau-raster": {
                        "style": "merged-tableau-raster/style.json",
                        "tilejson": {"bounds": [-180, -85.0511, 180, 85.0511]},
                    }
                },
            },
            indent=2,
        )
        + "\n"
    )


def main() -> None:
    if not TILE_ROOT.exists():
        raise SystemExit(f"Missing merged tile folder: {TILE_ROOT}")
    tiles = collect_tiles()
    if not tiles:
        raise SystemExit(f"No PNG tiles found under {TILE_ROOT}")
    build_mbtiles(tiles)
    write_tileserver_files()
    print(f"Tiles packed: {len(tiles)}")
    print(f"Wrote MBTiles: {MBTILES}")
    print(f"Wrote config: {CONFIG_JSON}")
    print(f"Wrote style: {STYLE_JSON}")


if __name__ == "__main__":
    main()
