The rasters overlap geographically, but **cannot be overlaid directly cell by cell** because their CRSs and grids differ. I recommend using the land-cover raster’s EPSG:5070 30 m grid as the common grid, warping elevation with bilinear interpolation, and preserving land-cover categories with nearest-neighbor resampling. The check found 3,211,251 cells valid in both layers within Centre County.

- [results.csv](sandbox:/tmp/gis_run_atq5govs/workspace/results.csv)
- [decision_note.md](sandbox:/tmp/gis_run_atq5govs/workspace/decision_note.md)
- [analysis.py](sandbox:/tmp/gis_run_atq5govs/workspace/analysis.py)

The note flags that elevation’s vertical units are not encoded in the raster metadata.