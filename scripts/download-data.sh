#!/usr/bin/env bash
set -euo pipefail

REPO="alimashihabudeen/singapore-offline-openstreetmap-tiles"
TAG="${TAG:-v1-map-data}"
DEST="${DEST:-$HOME/sg-osm-tiles}"

BASE_URL="https://github.com/${REPO}/releases/download/${TAG}"

mkdir -p "$DEST"

download_file() {
  local name="$1"
  local url="${BASE_URL}/${name}"
  local target="${DEST}/${name}"

  if [[ -s "$target" ]]; then
    echo "Already exists: $target"
    return
  fi

  echo "Downloading $name..."
  curl -L --fail --continue-at - --output "$target" "$url"
}

download_file "sg_enhanced_z16.mbtiles"
download_file "singapore_tiles_sg_tableau_world_z0_z6.mbtiles"

echo
echo "Data files are ready in: $DEST"
ls -lh "$DEST"/sg_enhanced_z16.mbtiles "$DEST"/singapore_tiles_sg_tableau_world_z0_z6.mbtiles
