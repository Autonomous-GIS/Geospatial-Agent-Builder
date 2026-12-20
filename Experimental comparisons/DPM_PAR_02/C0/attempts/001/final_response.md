Prepared and validated the three outputs:

- [miami_elevation.tif](sandbox:/tmp/gis_run_9sgrc0zi/workspace/miami_elevation.tif)
- [miami_landcover.tif](sandbox:/tmp/gis_run_9sgrc0zi/workspace/miami_landcover.tif)
- [grid_metadata.json](sandbox:/tmp/gis_run_9sgrc0zi/workspace/grid_metadata.json)

Both rasters use the same EPSG:5070 grid: 2,604 × 3,347 pixels at 30 m resolution, with matching extent and county mask. Land cover retains its native categorical grid; elevation was bilinearly reprojected to it. Pixels outside Miami-Dade County are nodata.