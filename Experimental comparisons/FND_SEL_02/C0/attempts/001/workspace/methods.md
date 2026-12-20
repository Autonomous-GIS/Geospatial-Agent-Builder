# Methods: developed-land share by county

## Measure
For each county, developed-land extent is the estimated area in land-cover classes 21–24 divided by Census county land area. The share is reported as a percent. Class values 21 (developed open space), 22 (low intensity), 23 (medium intensity), and 24 (high intensity) are interpreted using the standard NLCD land-cover scheme; the supplied raster has no accompanying class legend or year metadata, so this interpretation is an assumption.

## Processing
- Inputs: `landcover_fl.tif` and `counties.geojson` from the supplied data directory.
- Selected Miami-Dade (GEOID 12086), Broward (12011), and Palm Beach (12099) county polygons.
- Reprojected county geometries from CRS84 to the raster's NAD83 / Conus Albers equal-area CRS (EPSG:5070). The raster has 30 m square cells (900 m² each), making cell-count area estimates comparable across counties.
- Included raster-cell centers falling inside each county polygon (standard center-based rasterization; boundary cells are not expanded with an all-touched rule). Summed cells coded 21–24 and multiplied by 900 m². Raster nodata (0) is excluded.
- Denominator is the county `CENSUSAREA` attribute in square miles, converted to km² (1 sq mi = 2.589988110336 km²). This is a land-area denominator rather than total polygon area including water. Share = developed area / county land area × 100.

The resulting areas are raster estimates; differences from official land area and treatment of boundary cells can affect the reported share. Results describe the supplied raster only, not necessarily current conditions.
