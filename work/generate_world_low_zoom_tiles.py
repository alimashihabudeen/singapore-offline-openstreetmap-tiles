from __future__ import annotations

import math
import os
import zipfile
from pathlib import Path

import geopandas as gpd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(os.environ.get("SG_OSM_TILES_DIR", Path.home() / "sg-osm-tiles"))
OUT_DIR = ROOT / "tableau-low-zoom-world-tiles" / "world_low_zoom_tiles_z0_z6_xyz"
ZIP_PATH = ROOT / "tableau-low-zoom-world-tiles" / "world_low_zoom_tiles_z0_z6_xyz.zip"
SOURCE = Path(
    os.environ.get(
        "NATURAL_EARTH_SHP",
        ROOT / "source_data" / "naturalearth" / "ne_110m_admin_0_countries.shp",
    )
)

TILE_SIZE = 256
MAX_ZOOM = 6
MAX_LAT = 85.0511287798066

STYLE = {
    "ocean": (178, 220, 232, 255),
    "land": (242, 239, 228, 255),
    "land_outline": (168, 160, 144, 255),
    "border": (186, 178, 162, 255),
    "label": (51, 51, 51, 255),
    "label_halo": (255, 255, 255, 238),
    "marker": (52, 74, 138, 255),
    "marker_halo": (255, 255, 255, 245),
}

FEATURE_POINTS = [
    {"name": "Singapore", "lon": 103.8198, "lat": 1.3521, "min_zoom": 5},
]


def lonlat_to_global_px(lon: float, lat: float, zoom: int, scale: int = 1) -> tuple[float, float]:
    lat = max(min(lat, MAX_LAT), -MAX_LAT)
    sin_lat = math.sin(math.radians(lat))
    world = TILE_SIZE * (2**zoom) * scale
    x = (lon + 180.0) / 360.0 * world
    y = (0.5 - math.log((1 + sin_lat) / (1 - sin_lat)) / (4 * math.pi)) * world
    return x, y


def tile_lonlat_bounds(x: int, y: int, zoom: int) -> tuple[float, float, float, float]:
    n = 2**zoom

    def tile_y_to_lat(ty: int) -> float:
        lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * ty / n)))
        return math.degrees(lat_rad)

    west = x / n * 360.0 - 180.0
    east = (x + 1) / n * 360.0 - 180.0
    north = tile_y_to_lat(y)
    south = tile_y_to_lat(y + 1)
    return west, south, east, north


def ring_to_points(coords, zoom: int, tile_x: int, tile_y: int, scale: int) -> list[tuple[float, float]]:
    ox = tile_x * TILE_SIZE * scale
    oy = tile_y * TILE_SIZE * scale
    return [
        (px - ox, py - oy)
        for lon, lat in coords
        for px, py in [lonlat_to_global_px(float(lon), float(lat), zoom, scale)]
    ]


def iter_polygons(geometry):
    if geometry.geom_type == "Polygon":
        yield geometry
    elif geometry.geom_type == "MultiPolygon":
        yield from geometry.geoms


def draw_polygon(draw: ImageDraw.ImageDraw, polygon, zoom: int, x: int, y: int, scale: int) -> None:
    exterior = ring_to_points(polygon.exterior.coords, zoom, x, y, scale)
    if len(exterior) >= 3:
        draw.polygon(exterior, fill=STYLE["land"])
        draw.line(exterior, fill=STYLE["land_outline"], width=max(1, scale))
    for interior in polygon.interiors:
        hole = ring_to_points(interior.coords, zoom, x, y, scale)
        if len(hole) >= 3:
            draw.polygon(hole, fill=STYLE["ocean"])


def draw_label(draw: ImageDraw.ImageDraw, row, zoom: int, x: int, y: int, scale: int, font) -> None:
    if zoom < 3:
        return
    pop_est = row.get("pop_est") or 0
    min_pop = {3: 90_000_000, 4: 35_000_000, 5: 10_000_000, 6: 2_000_000}.get(zoom, 0)
    if pop_est < min_pop:
        return

    point = row.geometry.representative_point()
    px, py = lonlat_to_global_px(point.x, point.y, zoom, scale)
    tx = px - x * TILE_SIZE * scale
    ty = py - y * TILE_SIZE * scale
    if not (-40 * scale <= tx <= (TILE_SIZE + 40) * scale and -20 * scale <= ty <= (TILE_SIZE + 20) * scale):
        return

    name = row["name"]
    bbox = draw.textbbox((0, 0), name, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pos = (tx - tw / 2, ty - th / 2)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        draw.text((pos[0] + dx * scale, pos[1] + dy * scale), name, font=font, fill=STYLE["label_halo"])
    draw.text(pos, name, font=font, fill=STYLE["label"])


def draw_feature_point(
    draw: ImageDraw.ImageDraw,
    feature: dict[str, float | str | int],
    zoom: int,
    x: int,
    y: int,
    scale: int,
    font,
) -> None:
    if zoom < int(feature["min_zoom"]):
        return

    px, py = lonlat_to_global_px(float(feature["lon"]), float(feature["lat"]), zoom, scale)
    tx = px - x * TILE_SIZE * scale
    ty = py - y * TILE_SIZE * scale
    if not (-60 * scale <= tx <= (TILE_SIZE + 60) * scale and -20 * scale <= ty <= (TILE_SIZE + 20) * scale):
        return

    radius = max(2 * scale, 4)
    draw.ellipse((tx - radius, ty - radius, tx + radius, ty + radius), fill=STYLE["marker_halo"])
    draw.ellipse((tx - radius / 2, ty - radius / 2, tx + radius / 2, ty + radius / 2), fill=STYLE["marker"])

    name = str(feature["name"])
    text_pos = (tx + 4 * scale, ty - 7 * scale)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        draw.text((text_pos[0] + dx * scale, text_pos[1] + dy * scale), name, font=font, fill=STYLE["label_halo"])
    draw.text(text_pos, name, font=font, fill=STYLE["label"])


def load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        # Closest installed macOS font to the Klokantech Noto Sans vector glyph stack.
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def make_zip(tile_root: Path, zip_path: Path) -> None:
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in sorted(tile_root.rglob("*.png")):
            zf.write(path, path.relative_to(tile_root))


def main() -> None:
    if not SOURCE.exists():
        raise SystemExit(f"Missing source shapefile: {SOURCE}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    world = gpd.read_file(SOURCE).to_crs("EPSG:4326")
    world["bounds_tuple"] = world.geometry.bounds.apply(tuple, axis=1)

    scale = 3
    font_by_zoom = {z: load_font(max(9, (8 + z) * scale)) for z in range(MAX_ZOOM + 1)}

    for z in range(MAX_ZOOM + 1):
        limit = 2**z
        for x in range(limit):
            for y in range(limit):
                west, south, east, north = tile_lonlat_bounds(x, y, z)
                img = Image.new("RGBA", (TILE_SIZE * scale, TILE_SIZE * scale), STYLE["ocean"])
                draw = ImageDraw.Draw(img)

                for _, row in world.iterrows():
                    minx, miny, maxx, maxy = row["bounds_tuple"]
                    if maxx < west or minx > east or maxy < south or miny > north:
                        continue
                    for polygon in iter_polygons(row.geometry):
                        draw_polygon(draw, polygon, z, x, y, scale)

                if z >= 2:
                    for _, row in world.sort_values("pop_est").iterrows():
                        draw_label(draw, row, z, x, y, scale, font_by_zoom[z])
                for feature in FEATURE_POINTS:
                    draw_feature_point(draw, feature, z, x, y, scale, font_by_zoom[z])

                img = img.resize((TILE_SIZE, TILE_SIZE), Image.Resampling.LANCZOS).convert("RGB")
                tile_path = OUT_DIR / str(z) / str(x) / f"{y}.png"
                tile_path.parent.mkdir(parents=True, exist_ok=True)
                img.save(tile_path, "PNG", optimize=True)
        print(f"Rendered zoom {z}: {limit * limit} tiles")

    make_zip(OUT_DIR, ZIP_PATH)
    print(f"Wrote {ZIP_PATH}")


if __name__ == "__main__":
    main()
