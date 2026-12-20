Created all four deliverables in `AGENT_WORKSPACE`:

- [align_study_rasters.py](sandbox:/tmp/gis_run_4wyalj7h/workspace/align_study_rasters.py) — reusable utility; accepts `--data-dir` and `--output-dir`.
- [centre_elevation_aligned.tif](sandbox:/tmp/gis_run_4wyalj7h/workspace/centre_elevation_aligned.tif)
- [centre_landcover_aligned.tif](sandbox:/tmp/gis_run_4wyalj7h/workspace/centre_landcover_aligned.tif)
- [grid_checks.json](sandbox:/tmp/gis_run_4wyalj7h/workspace/grid_checks.json)

Both rasters use the land-cover grid’s EPSG:5070 CRS and 30 m pixel lattice, have identical dimensions (3164 × 2149) and transform, and are masked to Centre County. Elevation was resampled bilinearly; categorical land cover used nearest neighbor. The checks report matching grids and 3,211,251 joint-valid county pixels.