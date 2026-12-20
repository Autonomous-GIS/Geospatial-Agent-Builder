# Fitness for use: Coconino County joint raster coverage

## Finding

The supplied elevation and land-cover rasters jointly represent **53,678,910 of 53,686,665 county grid cells** on the land-cover grid (99.9856%). This corresponds to an estimated **48,311.019 km² (18,652.99 mi²)** of jointly covered 30 m cells. The center-in-polygon county grid area is 48,317.999 km²; the projected county polygon area is 48,317.984 km². The cell-based area is an estimate, not a replacement for the vector area.

There are **7,755 county cells (0.0144%)** without valid data in both inputs combined (about 6.979 km² by cell area). Individually, land cover is valid in 53,679,359 cells (99.9864%) and elevation in 53,679,438 cells (99.9865%). The small shortfall is therefore localized missing coverage, not a major county-wide extent mismatch.

## Deliverable raster

`joint_coverage.tif` is a single-band, 0/1 GeoTIFF on the land-cover raster's **EPSG:5070, 30 m** grid, cropped to the Coconino County bounding window. **1** means the pixel center lies inside Coconino County and both source rasters are valid at the aligned cell; **0** means outside the county or not jointly valid. It has no NoData value, so zeros are explicit non-coverage. The elevation raster's validity mask was warped to this grid using nearest-neighbor; elevation values themselves were not resampled or included in this output.

## Fitness and cautions

- **Good for geographic screening / common-footprint masking:** the overlap is nearly county-wide, and the output can consistently exclude cells lacking either input.
- **Not sufficient by itself for quantitative joint analysis:** use a common grid and resample the elevation values with a method suited to the analysis (usually bilinear for continuous elevation; nearest-neighbor is appropriate for categorical land cover). Apply the joint mask after alignment and inspect the small gaps, especially if a model is sensitive to edge locations.
- County membership is rasterized using pixel-center inclusion. Thus boundary cells are approximate, and area totals depend on the 30 m grid.
- This is a **coverage** assessment only. The available inputs do not establish land-cover class definitions/date or elevation vertical datum, accuracy, and currency; confirm those metadata and analytical compatibility before drawing substantive conclusions.

## Method

The Coconino feature (`GEOID` 04005) in `counties.geojson` was projected from CRS84 to EPSG:5070. The county polygon was rasterized on the land-cover grid. Valid-data masks were taken from each source's raster mask/NoData metadata; the elevation validity mask was nearest-neighbor aligned to the land-cover grid, and the masks were intersected within the county. Full counts and machine-readable details are in `coconino_joint_coverage.json`.
