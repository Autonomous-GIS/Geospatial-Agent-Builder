**Direct pixelwise analysis is not suitable:** the rasters have different CRSs, dimensions, and affine grids. The test warp found valid elevation and land-cover data across all 3,211,251 Centre County cells selected using a pixel-center inclusion rule.

Use the land-cover raster’s native EPSG:5070, 30 m grid as the shared target. Keep land-cover codes unchanged and, if elevation is a continuous surface, bilinearly warp it to that exact grid with nodata handled explicitly. The data do not document source dates, elevation units or vertical reference, or the land-cover legend, so scientific comparability remains unverified.

- [results.csv](sandbox:/tmp/gis_run_yzg7t9o_/workspace/results.csv)
- [decision_note.md](sandbox:/tmp/gis_run_yzg7t9o_/workspace/decision_note.md) — 296 words
- [analysis.py](sandbox:/tmp/gis_run_yzg7t9o_/workspace/analysis.py)
