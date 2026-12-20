Completed and verified the requested files:

- [align_study_rasters.py](sandbox:/tmp/gis_run_aw0s0bb1/workspace/align_study_rasters.py) — reusable command-line utility; defaults to `AGENT_DATA_DIR` and `AGENT_WORKSPACE`, with `--data-dir`, `--out-dir`, and `--county` options.
- [centre_elevation_aligned.tif](sandbox:/tmp/gis_run_aw0s0bb1/workspace/centre_elevation_aligned.tif)
- [centre_landcover_aligned.tif](sandbox:/tmp/gis_run_aw0s0bb1/workspace/centre_landcover_aligned.tif)
- [grid_checks.json](sandbox:/tmp/gis_run_aw0s0bb1/workspace/grid_checks.json) — records input metadata, processing choices, output grid, and validation results.

Both rasters share the land-cover reference grid: **EPSG:5070, 30 m, 3164 × 2149**. Land-cover codes were copied without resampling; elevation was bilinearly reprojected. Validation confirmed matching grid geometry, preserved land-cover values, and 3,211,251 valid pixels in each output, all within the county mask.

The inputs do not specify acquisition dates, the land-cover legend, elevation vertical units/datum, or positional accuracy. No independent control locations were supplied, so geolocation accuracy is not verified. Grid compatibility alone does not establish that the measurements are scientifically comparable.
