The rasters are **not directly compatible for pixel-by-pixel analysis**: they differ in CRS, dimensions, resolution, and grid transform. Both have valid data across sampled Centre County pixel centers, but that does not make their cells align.

The recommended setup is to use the land-cover raster’s native **EPSG:5070 30 m grid** as the reference, reproject elevation to it using bilinear resampling if its continuous-value interpretation is confirmed, and apply the Centre County boundary and shared valid-data mask. The raster metadata does not establish elevation units or vertical datum, or the land-cover legend and date; confirm those before interpreting results.

Artifacts are in the workspace:

- [results.csv](sandbox:/tmp/gis_run_dy9m15on/workspace/results.csv)
- [decision_note.md](sandbox:/tmp/gis_run_dy9m15on/workspace/decision_note.md) — 255 words
- [analysis.py](sandbox:/tmp/gis_run_dy9m15on/workspace/analysis.py)