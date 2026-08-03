# Developer Guide: Offline Tableau Singapore Maps

Use this page as the Confluence runbook for future updates to the offline
Singapore OpenStreetMap tiles used by Tableau.

## 1. Purpose

This project builds and maintains an offline map package for Tableau covering:

- World low zoom raster tiles for zoom levels 0-6.
- Singapore detailed OpenStreetMap vector tiles for zoom levels 7-16.
- TileServer GL preview styles for visual tuning.
- Tableau-ready PNG tile export using the path layout `normal/{z}/{x}/{y}.png`.

The repository stores scripts, styles, sprites, and configuration. Large MBTiles,
PBF files, rendered PNG tiles, and zip outputs stay outside Git.

## 2. Repository And Runtime Folders

Recommended local layout:

```text
/Users/<user>/Documents/Codex/
  singapore-offline-openstreetmap-tiles/   # Git repository
  sg-osm-tiles/                            # Runtime data folder, not committed
```

Important repository paths:

```text
runtime-config/config-hybrid.json
runtime-config/styles/sg-tableau-world-lowzoom/style.json
runtime-config/styles/sg-tableau/style.json
work/export_final_tableau_png_tiles.py
scripts/download-data.sh
DATA_FILES.md
```

Important runtime paths:

```text
/Users/<user>/Documents/Codex/sg-osm-tiles/
  config-hybrid.json
  sg_enhanced_z16.mbtiles
  singapore_tiles_sg_tableau_world_z0_z6.mbtiles
  fonts/
  styles/
```

## 3. Prerequisites

Install these before running the map server or export workflow:

- Git
- Docker Desktop
- Python 3
- Enough disk space for MBTiles, exported PNG tiles, and zip outputs

Check Docker:

```bash
docker --version
docker ps
```

## 4. Clone The Repository

```bash
cd /Users/<user>/Documents/Codex
git clone https://github.com/alimashihabudeen/singapore-offline-openstreetmap-tiles.git
cd singapore-offline-openstreet

## 5. Prepare Runtime Folder

Create the runtime folder:

```bash
mkdir -p /Users/<user>/Documents/Codex/sg-osm-tiles
```

Copy runtime config and styles from the repository:

```bash
cd /Users/<user>/Documents/Codex/singapore-offline-openstreetmap-tiles

cp runtime-config/config-hybrid.json \
  /Users/<user>/Documents/Codex/sg-osm-tiles/config-hybrid.json

mkdir -p /Users/<user>/Documents/Codex/sg-osm-tiles/styles

cp -R runtime-config/styles/sg-tableau \
  /Users/<user>/Documents/Codex/sg-osm-tiles/styles/

cp -R runtime-config/styles/sg-tableau-world-lowzoom \
  /Users/<user>/Documents/Codex/sg-osm-tiles/styles/
```

## 6. Add Required MBTiles

Required files:

```text
sg_enhanced_z16.mbtiles
singapore_tiles_sg_tableau_world_z0_z6.mbtiles
```

Preferred download method:

```bash
cd /Users/<user>/Documents/Codex/singapore-offline-openstreetmap-tiles
./scripts/download-data.sh
```

Manual method:

```bash
cp ~/Downloads/sg_enhanced_z16.mbtiles \
  /Users/<user>/Documents/Codex/sg-osm-tiles/

cp ~/Downloads/singapore_tiles_sg_tableau_world_z0_z6.mbtiles \
  /Users/<user>/Documents/Codex/sg-osm-tiles/
```

Validate:

```bash
ls -lh /Users/<user>/Documents/Codex/sg-osm-tiles/*.mbtiles
```

See `DATA_FILES.md` for release asset details.

## 7. Start TileServer GL

Stop an existing container if needed:

```bash
docker rm -f tileserver-gl
```

Start TileServer:

```bash
cd /Users/<user>/Documents/Codex/sg-osm-tiles

docker run --rm -it \
  --name tileserver-gl \
  -v "$PWD:/data" \
  -p 8080:8080 \
  maptiler/tileserver-gl \
  --config /data/config-hybrid.json
```

If the container is already running and only styles changed:

```bash
docker restart tileserver-gl
```

Preview:

```text
http://localhost:8080/styles/sg-tableau-world-lowzoom/
```

Useful test locations:

```text
Tuas Bay:
http://localhost:8080/styles/sg-tableau-world-lowzoom/?raster#16/1.3147/103.6385

Zoom 14 west Singapore:
http://localhost:8080/styles/sg-tableau-world-lowzoom/?raster#14/1.3105/103.6551
```

## 8. Style Update Workflow

Edit styles in the Git repository first:

```text
runtime-config/styles/sg-tableau-world-lowzoom/style.json
runtime-config/styles/sg-tableau/style.json
```

Validate JSON:

```bash
python3 -c 'import json; json.load(open("runtime-config/styles/sg-tableau-world-lowzoom/style.json")); print("world-lowzoom ok")'
python3 -c 'import json; json.load(open("runtime-config/styles/sg-tableau/style.json")); print("sg-tableau ok")'
```

Copy updated styles to the runtime folder:

```bash
cp runtime-config/styles/sg-tableau-world-lowzoom/style.json \
  /Users/<user>/Documents/Codex/sg-osm-tiles/styles/sg-tableau-world-lowzoom/style.json

cp runtime-config/styles/sg-tableau/style.json \
  /Users/<user>/Documents/Codex/sg-osm-tiles/styles/sg-tableau/style.json
```

Restart TileServer and refresh the browser:

```bash
docker restart tileserver-gl
```

## 9. Current Style Decisions

These choices were made after comparing the offline map with online
OpenStreetMap around Tuas, Tuas Bay, Jurong Island, and western Singapore.

Water:

- Ocean and inland water are separate style layers.
- Water is clearly blue so it does not blend into land.
- Inland water uses the same blue family with slightly different outlines.

Industrial and military land:

- Industrial/commercial/retail land is pale lavender/pink, similar to OSM.
- Military land is pale pink.
- This helps avoid industrial areas reading as water.

Landfill, grass, and parks:

- Landfill-like or generic landcover areas around Tuas Bay use a brighter green.
- Grass and parks use the same bright light green.
- Generic landcover is light green instead of beige, so reclaimed/landfill areas
  are easier to distinguish from water.

Boundary:

- Boundary lines are subtle purple dashed lines, similar to online OSM.

Rail and MRT:

- Rail/MRT lines use neutral grey instead of blue.
- This prevents MRT corridors from being confused with drains or water.

Labels:

- House/building numbers start at higher zoom levels to avoid clutter.
- Fonts use locally served `Noto Sans Regular` glyphs.

## 10. Export Tableau PNG Tiles

Start TileServer first, then run:

```bash
cd /Users/<user>/Documents/Codex/singapore-offline-openstreetmap-tiles
python3 work/export_final_tableau_png_tiles.py
```

The exporter is resumable. If the export stops, restart TileServer and run the
same command again. Existing PNG tiles are skipped.

Optional environment variables:

```bash
export SG_OSM_TILES_DIR=/Users/<user>/Documents/Codex/sg-osm-tiles
export TABLEAU_TILE_EXPORT_WORKERS=4
export TABLEAU_TILE_EXPORT_RESUME=1
```

To force a clean re-export:

```bash
TABLEAU_TILE_EXPORT_RESUME=0 python3 work/export_final_tableau_png_tiles.py
```

Expected Tableau tile layout:

```text
normal/{z}/{x}/{y}.png
```

Typical output paths:

```text
/Users/<user>/Documents/Codex/sg-osm-tiles/tableau_tiles/normal_tableau_final_buffered
/Users/<user>/Documents/Codex/sg-osm-tiles/singapore_tiles_sg_tableau_final_buffered.zip
```

## 11. Validation Checklist

Check TileServer status:

```bash
docker ps --filter name=tileserver-gl
```

Check style endpoint:

```text
http://localhost:8080/styles/sg-tableau-world-lowzoom/
```

Check rendered tile count:

```bash
find /Users/<user>/Documents/Codex/sg-osm-tiles/tableau_tiles/normal_tableau_final_buffered \
  -name '*.png' | wc -l
```

Check zip structure:

```bash
unzip -l /Users/<user>/Documents/Codex/sg-osm-tiles/singapore_tiles_sg_tableau_final_buffered.zip | head
```

Check PNG dimensions:

```bash
sips -g pixelWidth -g pixelHeight \
  /Users/<user>/Documents/Codex/sg-osm-tiles/tableau_tiles/normal_tableau_final_buffered/16/51669/32500.png
```

Expected:

```text
pixelWidth: 256
pixelHeight: 256
```

## 12. GitHub Upload Checklist

Before pushing:

```bash
cd /Users/<user>/Documents/Codex/singapore-offline-openstreetmap-tiles
git status --short
python3 -c 'import json; json.load(open("runtime-config/styles/sg-tableau-world-lowzoom/style.json"))'
python3 -c 'import json; json.load(open("runtime-config/styles/sg-tableau/style.json"))'
```

Review changes:

```bash
git diff
```

Commit code and docs only:

```bash
git add README.md DATA_FILES.md docs/ runtime-config/ scripts/ work/
git commit -m "Update Singapore offline map styling and developer guide"
git push
```

Do not commit:

```text
*.mbtiles
*.osm.pbf
tableau_tiles/
*.zip
```

Large MBTiles should be uploaded as GitHub Release assets, not normal Git
files.

## 13. Troubleshooting

TileServer shows `Cannot GET /styles/...`:

- Validate the style JSON.
- Restart `tileserver-gl`.
- Confirm the style path exists inside `/Users/<user>/Documents/Codex/sg-osm-tiles/styles/`.

Icons or labels are missing:

- Confirm `sprite.json`, `sprite.png`, `sprite@2x.json`, and `sprite@2x.png`
  exist in the style folder.
- Confirm fonts exist under `/Users/<user>/Documents/Codex/sg-osm-tiles/fonts/`.
- Confirm style `glyphs` points to `http://localhost:8080/fonts/{fontstack}/{range}.pbf`.

Offline map still shows blue inside land:

- Check whether the MBTiles data marks the feature as `water`.
- Style changes can recolor layers, but they cannot turn water geometry into
  land unless the vector tile data includes a landuse or landcover polygon for
  that area.

Tableau shows blank areas:

- Export buffered surrounding tiles.
- Re-run the exporter after restarting TileServer.
- Verify the zip contains `normal/{z}/{x}/{y}.png`.
