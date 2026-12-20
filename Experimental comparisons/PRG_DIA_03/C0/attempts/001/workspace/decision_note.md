# Centre County land-cover histogram: implementation comparison

## Decision
Use the tiled/windowed implementation for routine production: it produces the same histogram while bounding working memory to one 512 × 512 tile (plus its mask). Keep the direct implementation as a simple reference/check for this county-scale job; its whole county bounding window is convenient and fast enough when memory is ample.

## Method and result
Both implementations read `landcover_pa.tif` and the unique `Centre`, Pennsylvania (`STATEFP=42`) polygon from `counties.geojson`, reproject the county to the raster CRS, and select pixels whose centers fall inside the polygon (`all_touched=False`). Raster nodata/masked cells are excluded. The direct version reads/masks the complete county bounding window once; the windowed version streams non-overlapping 512 × 512 tiles over that same window and accumulates class counts. A pixel area is computed from the raster affine transform (0.0900 ha/pixel); CSV area fields are count × pixel area.

The two methods counted 3,211,251 and 3,211,251 valid in-county pixels, respectively, across 15 classes. Per-class counts match exactly; largest absolute class-count difference: 0. `results.csv` contains class codes, counts, differences, and areas. The supplied raster has no class-name legend, so classes are reported as numeric raster values rather than guessed labels.

## Caveats
This is a raster-cell histogram, not an area-weighted vector land-cover estimate; boundary inclusion follows the stated pixel-center rule. Tiling reduces peak read/mask memory, with some additional loop overhead. Paths are resolved from `AGENT_DATA_DIR` and `AGENT_WORKSPACE`; rerun `analysis.py` to regenerate both deliverables.
