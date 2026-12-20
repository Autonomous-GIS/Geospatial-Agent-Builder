# Methods: King County terrain steepness by 2024 land cover

## Inputs

- `elevation_wa.tif`: float32 elevation raster, EPSG:4269, approximately 1 arc-second geographic grid, NoData = -9999. No vertical-unit or vertical-datum metadata was present. Elevations were **assumed to be metres** based on the magnitude and regional context; verify against source documentation before using results for engineering or regulatory purposes.
- `landcover_wa.tif`: uint8 categorical raster, EPSG:5070, 30 m square cells, NoData = 0. The supplied dataset is treated as the requested 2024 land cover. Forest is defined as codes 41/42/43; all other nonzero codes are grouped as other land cover.
- `counties.geojson`: King County, Washington selected by `STATEFP=53`, `NAME=King` (GEOID 53033), then projected to EPSG:5070.

## Processing

1. Read only the land-cover window overlapping the projected county bounds, with a 2-cell halo. Rasterized the county polygon onto that window with cell-center inclusion (`all_touched=False`). The 30 m land-cover grid defines the analysis grid.
2. Reprojected the elevation data directly to the matching land-cover window using rasterio/GDAL bilinear resampling, preserving the destination transform and CRS and propagating source NoData to NaN. No elevation-unit conversion was made; the assumed metres are used with projected horizontal units in metres.
3. Calculated slope in degrees using central finite differences on the 30 m projected grid: `dz/dx = (z[east] - z[west]) / 60 m`, `dz/dy = (z[north] - z[south]) / 60 m`, and `atan(sqrt((dz/dx)^2 + (dz/dy)^2))`. The derivative is retained only when the center and four cardinal neighboring DEM cells are valid. Cells on the processing-window edge are excluded; the halo prevents this from affecting county interior.
4. Kept county-center cells with nonzero land-cover class and valid terrain derivative. Each cell contributes equally. Area is cell count × 900 m²; slope summaries are arithmetic mean, median, percentiles, population standard deviation, minimum, and maximum.
5. Produced overall county rows and exploratory west/east rows. The west/east split is the midpoint of the county's EPSG:5070 easting bounding box; it is not a formal geographic/ecological subdivision.

## Outputs and validation

- `king_terrain_cover.csv`: one row for each cover group (Forested, Other land cover) within King County, west half, and east half. Area and percentages refer to the sampled valid overlap in that same geographic stratum; slope units are degrees.
- `geographic_summary.md`: plain-language countywide findings and broad spatial context.

The processed county raster contained valid slope/cover values for every selected county cell in this execution; all output groups are nonempty. Slope values were within 0–77.38°. These are computational checks, not independent validation of the DEM, land-cover source, vertical units, or real-world slope. Forest/nonforest groups combine potentially heterogeneous land-cover classes, and spatial patterns are confounded by geography. No causal or inferential significance claim is intended.

## Software and reproducibility notes

Processing used Python with rasterio/GDAL reprojection and rasterization, GeoPandas, NumPy, and SciPy available in the runtime. Bilinear resampling and the stated finite-difference scheme define the result; another terrain algorithm or DEM grid can produce different slopes. Source rasters were read-only and outputs were written to the workspace. The provided raster metadata did not identify source product versions, elevation acquisition date, vertical datum, or elevation units.
