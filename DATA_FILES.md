# Map Data Files

The repository stores code, scripts, styles, and configuration only. Large map
data files are not committed to Git because GitHub blocks normal repository
files larger than 100 MB.

Use GitHub Releases for these large binary assets.

## Required MBTiles Files

Place these files in the `sg-osm-tiles` working directory on each machine:

```text
sg_enhanced_z16.mbtiles
singapore_tiles_sg_tableau_world_z0_z6.mbtiles
```

Expected local layout:

```text
$SG_OSM_TILES_DIR/
  sg_enhanced_z16.mbtiles
  singapore_tiles_sg_tableau_world_z0_z6.mbtiles
  config-hybrid.json
  styles/
```

## File Purpose

`sg_enhanced_z16.mbtiles`

Detailed Singapore OpenStreetMap vector tiles used for zoom levels 7 and above.
This contains roads, labels, buildings, POIs, MRT/rail data, water, parks, and
other high-detail map features.

`singapore_tiles_sg_tableau_world_z0_z6.mbtiles`

Raster MBTiles package containing the full-world low-zoom tiles used for zoom
levels 0-6. This lets Tableau show a world map before zooming into Singapore.

## Current Source Files

On the original build machine, the files were located at:

```text
$SG_OSM_TILES_DIR/sg_enhanced_z16.mbtiles
$SG_OSM_TILES_DIR/singapore_tiles_sg_tableau_world_z0_z6.mbtiles
```

Approximate sizes:

```text
sg_enhanced_z16.mbtiles                         1.5 GB
singapore_tiles_sg_tableau_world_z0_z6.mbtiles  182 MB
```

## Uploading To GitHub Releases

Create a GitHub release such as:

```text
v1-map-data
```

Upload these files as release assets:

```text
sg_enhanced_z16.mbtiles
singapore_tiles_sg_tableau_world_z0_z6.mbtiles
```

Release page:

```text
https://github.com/<owner>/<repo>/releases
```

## Downloading On Another Machine

After the release assets are uploaded, run:

```bash
export MAP_DATA_REPO=<owner>/<repo>
./scripts/download-data.sh
```

The download script writes to `$HOME/sg-osm-tiles` by default. To use another
folder or another repository for release assets:

```bash
export SG_OSM_TILES_DIR=/path/to/sg-osm-tiles
export MAP_DATA_REPO=<owner>/<repo>
./scripts/download-data.sh
```

Or download the two files manually from GitHub Releases and place them in the
machine's `sg-osm-tiles` working directory.

## Validation

Check that both files exist:

```bash
ls -lh "$SG_OSM_TILES_DIR"/*.mbtiles
```

Check TileServer after the data files and runtime config are in place:

```bash
cd "$SG_OSM_TILES_DIR"

docker run --rm -it \
  --name tileserver-gl \
  --network mapnet \
  -v "$PWD:/data" \
  -p 8080:8080 \
  maptiler/tileserver-gl \
  --config /data/config-hybrid.json
```
