# King County land-cover coverage audit

## Decision
Developed land is **25.08% of all valid land-cover area** and **25.98% of valid nonwater land** (+0.90 percentage points when water is excluded). Missing coverage is reported separately and excluded from both denominators. The CSV contains category counts, estimated area, county-grid shares, and both developed-percentage calculations.

## Method and assumptions
Inputs: `landcover_wa.tif` and `counties.geojson` in `AGENT_DATA_DIR`. The raster is a 30 m, one-band uint8 GeoTIFF in EPSG:5070; pixel area is 900 m². King County, Washington (GEOID 53033) was projected to raster CRS. Cells are assigned to the county by center (`all_touched=False`); the four categories partition 6,358,059 in-county cells. Assumed NLCD-style legend (no legend metadata was supplied): code 0/declared NoData = missing; 11 = open water; 21–24 = developed; every other nonzero code = other valid land cover. Observed valid codes: 11, 12, 21, 22, 23, 24, 31, 41, 42, 43, 52, 71, 81, 82, 90, 95. The equal-area raster grid allows pixel counts to represent area.

## Limitations and use
This is a coverage/composition audit, not an independent thematic-accuracy assessment; verify the assumed class legend with authoritative product documentation before consequential use. The raster covers the county bounding box. Boundary positional accuracy and classification accuracy were not assessed. Missing means NoData within the county grid, not a valid non-developed class. Appropriate for county-level summary, not parcel-level decisions.
