# Centre County land-cover extract — decision note

Selected Centre County by Census GEOID **42027** from the supplied county GeoJSON. Reprojected its valid EPSG:4326 geometry to the raster CRS (EPSG:5070); the county overlaps the source raster. Extracted band 1 from `landcover_pa.tif` without resampling or changing stored class values. The output is cropped to the county bounding rectangle on the original 30 m grid, with pixels retained only when their centers fall within the county (`all_touched=False`). Source NoData (0) is retained for cells outside the polygon and for source NoData; the county boundary is therefore represented at raster resolution, not as a vector-perfect edge.

The deliverable is a single-band, tiled, DEFLATE-compressed GeoTIFF, preserving the source CRS, data type, resolution, and NoData. Class codes are not relabeled because no class legend was supplied. `metadata.csv` records provenance, grid and extraction choices, counts, and validation details.

Validation reopened the output and confirmed its CRS, transform, dimensions, band count, data type, and NoData; its masked-cell pattern and all valid values exactly match an independently recomputed Rasterio mask of the source. This validates the extraction against the supplied inputs, not the thematic accuracy or currency of the land-cover source.
