# Pennsylvania tract accounts and county reconciliation

## Deliverables
- `tract_accounts.csv` — one row per Pennsylvania census tract (3,446 rows).
- `county_reconciliation.csv` — one row per Pennsylvania county (67 rows), with direct county accounts and tract aggregates.
- This workflow and interpretation guide.

## Account definitions and inputs

**Population:** Tract values are `acs_pa.csv:total_population_est`, joined to tract polygons by 11-digit Census GEOID. Independent county values are `county_population.csv:population_2024`, filtered to Pennsylvania and joined by five-digit county GEOID. The tract reference period and full source/definition metadata are absent; the county field is labeled 2024. Treat these as two supplied accounts, not necessarily same-vintage measurements.

**Developed land:** `landcover_pa.tif` is a 30 m raster in EPSG:5070 (900 m² per full cell). Developed land is interpreted as codes 21–24 (developed open space, low, medium, and high intensity in the standard NLCD-style coding scheme). The GeoTIFF tags provide no usable class legend, product name, or year, so this is a code-convention interpretation and the product/vintage is unverified. This is classified-cell area, not impervious area, building footprint, or developed population.

Inputs used: `acs_pa.csv`, `county_population.csv`, `tracts_pa.gpkg`, `counties.geojson`, and `landcover_pa.tif`.

## Method
1. Inspected schemas, CRS, geometry types/validity, raster metadata and codes. The tract and county vector layers have EPSG:4326 metadata; the raster has EPSG:5070. Transformed vectors to raster CRS with `to_crs`; did not guess or assign CRS. All 3,446 tracts and 67 Pennsylvania counties passed validity checks. GEOIDs were zero-padded and checked for uniqueness and complete matches. Each tract matched one population row; each county matched one independent population row and one tract aggregate.
2. Joined tract population to tracts by GEOID (one-to-one). No rate, income or other intensive variable was summed.
3. Counted raster developed cells separately for every tract and every county polygon with center-based inclusion (`all_touched=False`). Included cells contribute a full 900 m²; boundary cells are not apportioned fractionally. Raster nodata (0) is excluded. County land is thus directly measured from county polygons, not computed by adding tract areas.
4. Aggregated tract population and developed-cell counts by the first five GEOID digits. Population residual = tract sum minus supplied county population. Developed residual = tract developed-cell sum minus direct county developed-cell count; reported both in area and as a percent of the county direct account. No renormalization or adjustment was applied.
5. Compared each county polygon with the union of its tract polygons. Counted developed-cell centers in the tract union outside the county, and in the county outside the tract union. Polygon-area differences are planar EPSG:5070 geometry diagnostics, not developed-land amounts; they include water and differences in geographic support.

## Results and material differences

### Population
Tract accounts sum to **13,018,639**; independent county accounts sum to **13,078,751**. Tract minus county is **−60,112 people (−0.46% of county total)** statewide. Differences vary by county: Chester −12,905 (−2.30%), Montgomery −11,617 (−1.32%), York −8,316 (−1.76%), Cumberland −7,193 (−2.61%), Allegheny +6,363 (+0.52%), and Philadelphia +5,790 (+0.37%). Pike has the largest absolute percentage difference (−2.81%). These are not a single statewide scaling or simple summation error. Different reference periods, source/estimation definitions, and possibly population-universe or geography differences could contribute, but available metadata do not permit apportioning the residual. Original values and signed differences are retained, not adjusted.

### Developed land
The direct county account is **17,708.311 km²**; tract accounts sum to **17,729.557 km²**, a net tract excess of **21.246 km² (0.12% of county account)**. This small net masks local differences: Union +8.213 km² (+9.84%), Delaware +19.384 km² (+5.87%), Philadelphia −16.470 km² (−4.85%), and Cumberland −12.070 km² (−3.30%).

The direct county masks contain 138,679 nodata cell centers (0.106% of 130,433,258 county-interior center cells); the tract masks contain 9,765 nodata centers (0.007% of 132,532,330 tract-interior centers when summed). Those cells are excluded and their land-cover class is unknown, so the developed totals have a small but unquantified nodata limitation. The pixel diagnostic indicates differences in geographic support rather than duplicate developed-cell counting: **342,069** developed-cell centers are in the tract union but outside the county polygon; **318,462** are in the county polygon but outside its tract union. Their net is +23,607 cells (+21.246 km²). No developed-cell center was counted in more than one tract (`overlap_excess_pixels` is zero for all counties under this center-inclusion rule). Local boundary differences can matter where boundaries cross developed areas. Tract and county polygons are not identical partitions. Their symmetric-difference area is not a land residual: Erie tract geography extends into Lake Erie (Erie tracts report about 1,966 km² of `AWATER`), whereas the county polygon excludes much of that water. Developed totals include only raster cells in the chosen developed classes.

## Output fields

### `tract_accounts.csv`
`tract_geoid` and `county_fips` are padded identifiers. `tract_population_est` is the supplied estimate. `developed_pixel_count`, `developed_area_km2`, and `developed_area_acres` are raster-derived. `geometry_center_pixel_count` counts raster cell centers inside the tract, `raster_nodata_pixel_count` counts nodata centers, and `raster_valid_coverage_pct` is the valid share. `raster_pixel_count` counts valid non-nodata cells. `ALAND` and `AWATER` are copied from the tract geography file in square metres; these are reference attributes, not denominators in the raster-area calculation.

### `county_reconciliation.csv`
`tract_population_sum` and `tract_developed_pixel_count` are sums of the tract accounts. `independent_county_population_2024` and `direct_county_developed_pixel_count`/area are direct county accounts. Signed comparisons are in `tract_minus_county_population`, `population_difference_pct_of_county`, `tract_minus_direct_developed_pixels`, `developed_difference_km2`, and `developed_difference_pct_of_direct`. The `direct_county_center_pixel_count`, `direct_county_nodata_pixel_count`, and `direct_county_valid_coverage_pct` document direct county raster coverage; tract equivalents report the sum of tract-mask counts. The `*_developed_pixels` diagnostics compare center-in-polygon membership. Geometry-area fields (`tract_union_area_km2`, `county_geometry_area_km2`, outside/uncovered areas, `symmetric_difference_km2`) compare polygon coverage and should not be confused with class-derived developed area.

## Validation and limitations
- Key/cardinality: 3,446 unique tract GEOIDs; 67 unique Pennsylvania county GEOIDs; complete input joins; 2–408 tracts per county. Delivered CSVs reopened with expected row counts and unique keys.
- Accounting: county tract aggregates sum to the tract totals; pixel areas use exactly 900 m² per cell; county signed developed residuals equal tract total minus direct county total. Outside-minus-gap diagnostics reproduce the net residual. No overlapping developed-cell centers were found across tract masks. All tract and county polygons were within the raster extent. Direct county masks had 138,679 nodata centers (0.106% of centers); tract masks summed to 9,765 nodata centers (0.007%). Nodata is excluded, not presumed undeveloped.
- Spatial method: center-in-polygon counts approximate boundaries at raster resolution; they are not fractional pixel-area integration. No polygon-total interpolation was performed.
- Unresolved: tract population year/universe; raster product, verified class legend, and date; county population source methodology; and boundary lineage/vintage. The population difference cannot be assigned uniquely to a cause, and developed-land amounts are conditional on interpreting classes 21–24 as developed. Direct county developed land uses the same raster as tract accounts, so it tests geographic aggregation consistency rather than corroborating the land-cover source independently.
- Outputs preserve supplied estimates and disagreements; they are not adjusted census counts. Developed-land values are raster-based estimates for the supplied geography and resolution.

## Reproducibility
Python environment versions observed: GeoPandas 1.2.0, pandas 2.3.3, rasterio 1.4.4. Generated artifacts are in the assigned workspace.
