# World Low-Zoom Tiles for Tableau Offline Maps

Generated tile pyramid:

- Zooms: `0` through `6`
- Tile size: `256x256`
- Projection: Web Mercator
- Format: PNG
- Style: light ocean, light land, country borders, selected country labels, Singapore marker at zooms `5-6`

Files:

- `world_low_zoom_tiles_z0_z6_xyz.zip`
  - Standard XYZ paths: `z/x/y.png`
- `world_low_zoom_tiles_z0_z6_tms.zip`
  - TMS-style flipped `y` paths: `z/x/y.png`

Use the package whose y-axis convention matches your existing Singapore/Tableau tile package.

Merge pattern:

- Keep these world tiles for zooms `0-6`
- Keep your Singapore detail tiles for zooms `7+` or `9+`, depending on where your detailed SG tiles begin
- If both packages contain the same `z/x/y.png`, the higher-detail Singapore tile should win for Singapore-focused zooms

