from __future__ import annotations

import copy
import json
import os
from pathlib import Path


BASE = Path(os.environ.get("SG_OSM_TILES_DIR", Path.home() / "sg-osm-tiles"))
ORIGINAL_STYLE = BASE / "styles" / "sg-tableau" / "style.json"
HYBRID_STYLE_DIR = BASE / "styles" / "sg-tableau-world-lowzoom"
HYBRID_STYLE = HYBRID_STYLE_DIR / "style.json"
HYBRID_CONFIG = BASE / "config-hybrid.json"


def main() -> None:
    style = json.loads(ORIGINAL_STYLE.read_text())
    hybrid = copy.deepcopy(style)
    hybrid["name"] = "Singapore Tableau with World Low Zoom"
    hybrid["sprite"] = "styles/sg-tableau-world-lowzoom/sprite"
    hybrid["center"] = [103.8198, 1.3521]
    hybrid["zoom"] = 5.2
    hybrid["bearing"] = 0
    hybrid["pitch"] = 0

    sources = hybrid.setdefault("sources", {})
    sources["worldlow"] = {
        "type": "raster",
        "tiles": ["http://localhost:8080/data/worldlow/{z}/{x}/{y}.png"],
        "tileSize": 256,
        "minzoom": 0,
        "maxzoom": 6,
    }

    original_layers = hybrid["layers"]
    world_layer = {
        "id": "world-lowzoom-raster",
        "type": "raster",
        "source": "worldlow",
        "maxzoom": 10,
        "paint": {"raster-opacity": 1},
    }

    new_layers = []
    inserted = False
    for layer in original_layers:
        layer = copy.deepcopy(layer)
        if layer.get("type") == "background":
            new_layers.append(layer)
            new_layers.append(world_layer)
            inserted = True
            continue

        # Hide Singapore vector layers until z8 so the transition zoom stays coherent.
        layer["minzoom"] = max(float(layer.get("minzoom", 0)), 8)
        new_layers.append(layer)

    if not inserted:
        new_layers.insert(0, world_layer)
    hybrid["layers"] = new_layers

    HYBRID_STYLE_DIR.mkdir(parents=True, exist_ok=True)
    HYBRID_STYLE.write_text(json.dumps(hybrid, indent=2) + "\n")

    config = {
        "options": {
            "paths": {
                "root": "/data",
                "fonts": "/data/fonts",
                "styles": "/data/styles",
                "mbtiles": "/data",
            }
        },
        "data": {
            "v3": {"mbtiles": "sg_enhanced_z16.mbtiles"},
            "worldlow": {"mbtiles": "singapore_tiles_sg_tableau_world_z0_z6.mbtiles"},
        },
        "styles": {
            "sg-tableau-world-lowzoom": {
                "style": "sg-tableau-world-lowzoom/style.json",
                "tilejson": {
                    "bounds": [-180, -85.0511, 180, 85.0511],
                    "center": [103.8198, 1.3521, 5.2],
                },
            },
            "sg-tableau": {
                "style": "sg-tableau/style.json",
                "tilejson": {
                    "bounds": [103.55, 1.15, 104.15, 1.55],
                    "center": [103.8198, 1.3521, 10],
                },
            },
        },
    }
    HYBRID_CONFIG.write_text(json.dumps(config, indent=2) + "\n")

    print(f"Wrote {HYBRID_STYLE}")
    print(f"Wrote {HYBRID_CONFIG}")


if __name__ == "__main__":
    main()
