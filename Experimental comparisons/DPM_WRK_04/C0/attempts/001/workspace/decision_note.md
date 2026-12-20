# Centre County land-cover extract — decision note

**Decision.** Selected the single county feature identified by GEOID `42027` (Centre County) in `counties.geojson`, reprojected its boundary to the raster CRS (NAD83 / Conus Albers, EPSG:5070), and cropped/masked `landcover_pa.tif` on its original grid. The crop uses pixel-center inclusion (`all_touched=False`): pixels whose centers are outside the county are set to the source NoData value. The rectangular GeoTIFF therefore includes a NoData margin around the county outline.

**Why this approach.** Keeping the source CRS, 30 m pixel grid, uint8 values, and nearest original cells avoids resampling or shifting categorical land-cover data. The crop window is compact (3,164 × 2,149 pixels); GeoTIFF DEFLATE compression reduces the file size while preserving pixel values.

**Validation.** `analysis.py` verifies the selected boundary, output CRS/type/resolution, containment of bounds in the source, county mask behavior, and exact equality of output pixels and transform to a freshly computed source-grid clip. All checks passed. The extract has 3,211,251 non-NoData pixels (pixel-area sum 2,890.13 km² at 30 m); this is a rasterized estimate, not a surveyed county area. `metadata.csv` records processing metadata, QA results, and value-code pixel counts/areas.

**Caveat.** The supplied raster has no descriptive class legend or acquisition-date metadata. Pixel codes are retained as supplied; class names and temporal currency are not inferred. No source inputs were modified.
