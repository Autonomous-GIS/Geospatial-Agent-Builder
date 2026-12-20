Created all four deliverables in the workspace:

- [terrain_cover_pipeline.py](sandbox:/tmp/gis_run_qub491yr/workspace/terrain_cover_pipeline.py) — reusable CLI workflow. It warps the DEM to the land-cover grid, calculates slope in degrees, and writes overall developed/other and per-class summaries.
- [travis_terrain_cover.csv](sandbox:/tmp/gis_run_qub491yr/workspace/travis_terrain_cover.csv) — results for Travis County.
- [grid_metadata.json](sandbox:/tmp/gis_run_qub491yr/workspace/grid_metadata.json) — grid, inputs, pixel counts, and method metadata.
- [test_terrain_cover_pipeline.py](sandbox:/tmp/gis_run_qub491yr/workspace/test_terrain_cover_pipeline.py) — lightweight unit tests.

In the valid analysis cells, mean slope was **2.883° for developed areas** and **4.090° for other land-cover areas**. The analysis used NLCD classes 21–24 as developed and included 2,965,026 valid cells. All three unit tests pass.

To rerun with the supplied inputs:

```bash
python terrain_cover_pipeline.py \
  --elevation elevation_tx.tif \
  --landcover landcover_tx.tif \
  --counties counties.geojson
```