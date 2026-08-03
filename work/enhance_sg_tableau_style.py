from __future__ import annotations

import json
import os
from pathlib import Path


BASE = Path(os.environ.get("SG_OSM_TILES_DIR", Path.home() / "sg-osm-tiles"))
STYLE_PATH = BASE / "styles" / "sg-tableau" / "style.json"


def expr_size(*stops):
    values = ["interpolate", ["linear"], ["zoom"]]
    for zoom, size in stops:
        values.extend([zoom, size])
    return values


def upsert_layer(layers, layer, before_id=None):
    layers[:] = [existing for existing in layers if existing.get("id") != layer["id"]]
    if before_id:
        for i, existing in enumerate(layers):
            if existing.get("id") == before_id:
                layers.insert(i, layer)
                return
    layers.append(layer)


def find_layer(layers, layer_id):
    for layer in layers:
        if layer.get("id") == layer_id:
            return layer
    raise KeyError(layer_id)


def normalize_font_stacks(layers) -> None:
    font_map = {
        "Noto Sans Regular": "Klokantech Noto Sans Regular",
        "Noto Sans Bold": "Klokantech Noto Sans Bold",
        "Noto Sans Italic": "Klokantech Noto Sans Italic",
        "Open Sans Regular": "Klokantech Noto Sans Regular",
        "Open Sans Bold": "Klokantech Noto Sans Bold",
        "Open Sans Italic": "Klokantech Noto Sans Italic",
    }
    for layer in layers:
        layout = layer.get("layout")
        if not isinstance(layout, dict):
            continue
        fonts = layout.get("text-font")
        if isinstance(fonts, list):
            layout["text-font"] = [font_map.get(font, font) for font in fonts]
        elif isinstance(fonts, str):
            layout["text-font"] = [font_map.get(fonts, fonts)]


def main() -> None:
    style = json.loads(STYLE_PATH.read_text())
    layers = style["layers"]
    normalize_font_stacks(layers)

    # Make existing labels arrive earlier and be easier to see.
    find_layer(layers, "place-labels")["minzoom"] = 7
    find_layer(layers, "place-labels")["layout"]["text-size"] = expr_size((7, 10), (10, 13), (13, 16), (16, 19))

    find_layer(layers, "park-labels")["minzoom"] = 11
    find_layer(layers, "park-labels")["layout"]["text-size"] = expr_size((11, 9), (14, 11), (16, 13))

    find_layer(layers, "poi-labels")["minzoom"] = 14
    find_layer(layers, "poi-labels")["layout"]["text-size"] = expr_size((14, 9), (16, 11))
    find_layer(layers, "poi-labels")["layout"]["text-optional"] = True
    find_layer(layers, "poi-labels")["paint"]["text-halo-width"] = 1.2

    # Keep rail/MRT names out of the generic road line-label layer. Stations have
    # their own label layer, otherwise names such as "Upper Thomson" appear twice.
    find_layer(layers, "road-labels")["filter"] = ["==", ["get", "network"], "road"]
    find_layer(layers, "road-ref-labels")["filter"] = [
        "all",
        ["has", "ref"],
        ["==", ["get", "network"], "road"],
    ]

    find_layer(layers, "mrt-icon-sprite")["minzoom"] = 12
    find_layer(layers, "mrt-icon-sprite")["layout"]["icon-size"] = expr_size((12, 0.42), (14, 0.58), (16, 0.82))
    find_layer(layers, "mrt-icon-sprite")["layout"]["icon-allow-overlap"] = True

    find_layer(layers, "mrt-station-labels")["minzoom"] = 13
    find_layer(layers, "mrt-station-labels")["layout"]["text-size"] = expr_size((13, 8.5), (15, 10), (16, 11.5))
    find_layer(layers, "mrt-station-labels")["layout"]["text-optional"] = True

    find_layer(layers, "road-labels")["minzoom"] = 12
    find_layer(layers, "road-labels")["layout"]["text-size"] = expr_size((12, 8), (14, 10), (16, 12))

    find_layer(layers, "boundaries")["paint"] = {
        "line-color": "#4f5b57",
        "line-width": expr_size((8, 0.8), (10, 1.0), (14, 1.25), (16, 1.5)),
        "line-opacity": 0.84,
    }

    find_layer(layers, "highways")["paint"] = {
        "line-color": "#d99b63",
        "line-width": expr_size((8, 0.85), (12, 2.1), (14, 3.8), (16, 6.2)),
        "line-opacity": 0.78,
    }

    find_layer(layers, "water")["paint"] = {
        "fill-color": "#b2dce8",
        "fill-opacity": 0.9,
    }

    find_layer(layers, "waterways")["paint"] = {
        "line-color": "#78bfd3",
        "line-width": expr_size((10, 0.45), (14, 1.05), (16, 1.7)),
        "line-opacity": 0.72,
    }

    find_layer(layers, "airport-icon-sprite")["minzoom"] = 8
    find_layer(layers, "airport-labels")["minzoom"] = 8

    rail_filter = [
        "any",
        [
            "in",
            ["get", "class"],
            ["literal", ["rail", "subway", "light_rail", "monorail"]],
        ],
        [
            "in",
            ["get", "subclass"],
            ["literal", ["rail", "subway", "light_rail", "monorail"]],
        ],
    ]
    for layer_id in ["rail-lines-casing", "rail-lines"]:
        layer = find_layer(layers, layer_id)
        layer["filter"] = rail_filter
        layer["minzoom"] = 10

    find_layer(layers, "rail-lines-casing")["paint"] = {
        "line-color": "#ffffff",
        "line-width": expr_size((10, 1.5), (13, 2.5), (16, 4.6)),
        "line-opacity": 0.9,
    }
    find_layer(layers, "rail-lines")["paint"] = {
        "line-color": "#8fa7b3",
        "line-width": expr_size((10, 0.75), (13, 1.35), (16, 2.45)),
        "line-opacity": 0.88,
    }

    # Category icons for common POIs. These use the existing sprite names.
    poi_kind = ["coalesce", ["get", "subclass"], ["get", "class"]]
    poi_icon_match = [
        "match",
        poi_kind,
        ["school", "kindergarten"],
        "school",
        ["college", "university"],
        "college",
        ["hospital", "clinic", "doctors"],
        "hospital",
        ["pharmacy"],
        "pharmacy",
        ["restaurant", "fast_food", "food_court", "cafe"],
        "restaurant",
        ["fuel", "charging_station"],
        "fuel",
        ["bank", "atm", "bureau_de_change"],
        "bank",
        ["toilets", "toilet"],
        "toilet",
        ["bus_stop", "bus_station"],
        "bus",
        ["taxi"],
        "taxi",
        ["bicycle_rental", "bicycle_parking"],
        "bicycle",
        ["playground"],
        "playground",
        ["park", "garden"],
        "park",
        ["golf", "golf_course", "miniature_golf"],
        "golf",
        ["mall", "supermarket", "convenience", "shop", "department_store", "marketplace"],
        "shop",
        ["museum", "gallery", "art_gallery"],
        "museum",
        ["hotel", "motel", "hostel", "guest_house"],
        "hotel",
        ["place_of_worship", "church", "temple", "mosque", "synagogue", "shrine"],
        "worship",
        ["police"],
        "police",
        ["fire_station"],
        "fire",
        ["post_office", "post_box"],
        "post",
        ["library"],
        "library",
        ["cinema", "theatre", "arts_centre"],
        "cinema",
        ["stadium", "sports_centre", "pitch", "tennis", "swimming_pool"],
        "sports",
        ["information", "tourism", "visitor_centre"],
        "info",
        ["town_hall", "courthouse", "community_centre"],
        "civic",
        ["parking", "parking_entrance"],
        "parking",
        ["ferry_terminal", "harbor", "harbour", "marina", "pier"],
        "ferry",
        "",
    ]
    upsert_layer(
        layers,
        {
            "id": "poi-category-icons",
            "type": "symbol",
            "source": "v3",
            "source-layer": "poi",
            "minzoom": 14,
            "filter": ["!=", poi_icon_match, ""],
            "layout": {
                "icon-image": poi_icon_match,
                "icon-size": expr_size((14, 0.45), (16, 0.7)),
                "text-field": ["get", "name:latin"],
                "text-font": ["Noto Sans Regular"],
                "text-size": expr_size((14, 8), (16, 10.5)),
                "text-offset": [0, 1.05],
                "text-anchor": "top",
                "icon-allow-overlap": False,
                "icon-ignore-placement": False,
                "text-optional": False,
            },
            "paint": {
                "text-color": "#56524b",
                "text-halo-color": "#ffffff",
                "text-halo-width": 1.1,
            },
        },
        before_id="poi-labels",
    )

    mrt_poi_filter = [
        "any",
        ["==", ["get", "class"], "railway"],
        ["==", ["get", "subclass"], "station"],
        ["==", ["get", "subclass"], "subway"],
        ["==", ["get", "subclass"], "halt"],
    ]
    find_layer(layers, "poi-labels")["filter"] = [
        "all",
        ["==", poi_icon_match, ""],
        ["!", mrt_poi_filter],
    ]

    upsert_layer(
        layers,
        {
            "id": "education-labels",
            "type": "symbol",
            "source": "v3",
            "source-layer": "poi",
            "minzoom": 14,
            "filter": [
                "in",
                poi_kind,
                ["literal", ["school", "kindergarten", "college", "university"]],
            ],
            "layout": {
                "text-field": ["get", "name:latin"],
                "text-font": ["Noto Sans Regular"],
                "text-size": expr_size((14, 9), (16, 11)),
                "text-offset": [0, 1.1],
                "text-anchor": "top",
                "text-optional": True,
            },
            "paint": {
                "text-color": "#5f5030",
                "text-halo-color": "#ffffff",
                "text-halo-width": 1.2,
            },
        },
        before_id="poi-labels",
    )

    school_name = ["coalesce", ["get", "name:latin"], ""]
    school_name_filter = [
        "any",
        ["!=", ["index-of", "School", school_name], -1],
        ["!=", ["index-of", "school", school_name], -1],
        ["!=", ["index-of", "Primary", school_name], -1],
        ["!=", ["index-of", "Secondary", school_name], -1],
        ["!=", ["index-of", "Preschool", school_name], -1],
        ["!=", ["index-of", "Pre-School", school_name], -1],
    ]
    upsert_layer(
        layers,
        {
            "id": "building-school-icons",
            "type": "symbol",
            "source": "v3",
            "source-layer": "building",
            "minzoom": 15,
            "filter": school_name_filter,
            "layout": {
                "icon-image": "school",
                "icon-size": expr_size((15, 0.45), (17, 0.62)),
                "icon-allow-overlap": False,
                "icon-ignore-placement": False,
                "text-optional": True,
            },
        },
        before_id="building-name-labels",
    )

    upsert_layer(
        layers,
        {
            "id": "sports-labels",
            "type": "symbol",
            "source": "v3",
            "source-layer": "poi",
            "minzoom": 15,
            "filter": [
                "in",
                ["get", "subclass"],
                ["literal", ["stadium", "sports_centre", "pitch", "tennis", "swimming_pool"]],
            ],
            "layout": {
                "text-field": ["get", "name:latin"],
                "text-font": ["Noto Sans Regular"],
                "text-size": expr_size((15, 9), (16, 10.5)),
                "text-offset": [0, 1.1],
                "text-anchor": "top",
                "text-optional": True,
            },
            "paint": {
                "text-color": "#2f6f3a",
                "text-halo-color": "#ffffff",
                "text-halo-width": 1.1,
            },
        },
        before_id="poi-labels",
    )

    # Park icon, separate from park polygon labels.
    upsert_layer(
        layers,
        {
            "id": "park-icons",
            "type": "symbol",
            "source": "v3",
            "source-layer": "park",
            "minzoom": 12,
            "layout": {
                "icon-image": "park",
                "icon-size": expr_size((12, 0.42), (16, 0.72)),
                "icon-allow-overlap": False,
                "icon-ignore-placement": False,
            },
        },
        before_id="park-labels",
    )

    # Block / unit style labels from OpenMapTiles housenumber and building layers.
    block_text_paint = {
        "text-color": "#6a604f",
        "text-halo-color": "#fff8ea",
        "text-halo-width": 1.1,
        "text-opacity": expr_size((15, 0.72), (16, 0.95)),
    }
    block_layout = {
        "text-field": ["get", "housenumber"],
        "text-font": ["Noto Sans Regular"],
        "text-size": expr_size((15, 8), (16, 10.5)),
        "text-allow-overlap": False,
        "text-ignore-placement": False,
    }
    upsert_layer(
        layers,
        {
            "id": "block-number-labels",
            "type": "symbol",
            "source": "v3",
            "source-layer": "housenumber",
            "minzoom": 15,
            "filter": ["has", "housenumber"],
            "layout": block_layout,
            "paint": block_text_paint,
        },
        before_id="poi-labels",
    )
    upsert_layer(
        layers,
        {
            "id": "building-block-number-labels",
            "type": "symbol",
            "source": "v3",
            "source-layer": "building",
            "minzoom": 16,
            "filter": ["has", "housenumber"],
            "layout": block_layout,
            "paint": block_text_paint,
        },
        before_id="poi-labels",
    )

    # Building names help dense operational maps feel more complete at max zoom.
    upsert_layer(
        layers,
        {
            "id": "building-name-labels",
            "type": "symbol",
            "source": "v3",
            "source-layer": "building",
            "minzoom": 16,
            "filter": ["has", "name:latin"],
            "layout": {
                "text-field": ["get", "name:latin"],
                "text-font": ["Noto Sans Regular"],
                "text-size": 10,
                "text-allow-overlap": False,
                "text-ignore-placement": False,
            },
            "paint": {
                "text-color": "#5c5548",
                "text-halo-color": "#ffffff",
                "text-halo-width": 1.1,
            },
        },
        before_id="poi-labels",
    )

    normalize_font_stacks(layers)
    find_layer(layers, "water-labels")["paint"] = {
        "text-color": "#4f94ad",
        "text-halo-color": "#e8f5f8",
        "text-halo-width": 1,
    }
    STYLE_PATH.write_text(json.dumps(style, indent=2) + "\n")
    print(f"Enhanced {STYLE_PATH}")


if __name__ == "__main__":
    main()
