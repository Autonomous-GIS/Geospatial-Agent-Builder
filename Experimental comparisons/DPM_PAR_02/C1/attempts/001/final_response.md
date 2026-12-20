Prepared and validated all three deliverables in the workspace:

- [miami_elevation.tif](sandbox:/tmp/gis_run_3tus7whl/workspace/miami_elevation.tif)
- [miami_landcover.tif](sandbox:/tmp/gis_run_3tus7whl/workspace/miami_landcover.tif)
- [grid_metadata.json](sandbox:/tmp/gis_run_3tus7whl/workspace/grid_metadata.json)

Both rasters share the same EPSG:5070 grid: 30 m pixels, 3,022 × 3,447 cells. They are masked to Miami-Dade County using the pixel-center rule. Elevation was bilinearly resampled; land cover retained its native categorical grid.