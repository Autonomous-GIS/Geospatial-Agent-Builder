Completed all four deliverables in the workspace:

- [align_study_rasters.py](sandbox:/tmp/gis_run_a9lgcups/workspace/align_study_rasters.py)
- [centre_elevation_aligned.tif](sandbox:/tmp/gis_run_a9lgcups/workspace/centre_elevation_aligned.tif)
- [centre_landcover_aligned.tif](sandbox:/tmp/gis_run_a9lgcups/workspace/centre_landcover_aligned.tif)
- [grid_checks.json](sandbox:/tmp/gis_run_a9lgcups/workspace/grid_checks.json)

Both rasters use the same EPSG:5070, 30 m grid, with dimensions 3164 × 2149, and are masked to Centre County. Elevation was resampled with bilinear interpolation; land cover retains its native categorical grid. The checks confirm exact grid equality and 3,211,251 valid pixels in each output. Grid alignment does not, by itself, prove feature-level co-registration.