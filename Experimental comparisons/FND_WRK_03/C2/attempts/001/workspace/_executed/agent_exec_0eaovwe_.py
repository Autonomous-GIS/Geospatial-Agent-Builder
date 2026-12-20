from pathlib import Path
import os,json
W=Path(os.environ['AGENT_WORKSPACE'])
workflow=r'''# Pennsylvania tract accounts and county reconciliation

## Deliverables

- `tract_accounts.csv` — one row per Pennsylvania census tract (3,446 rows).
- `county_reconciliation.csv` — one row per Pennsylvania county (67 rows), containing a direct county account and the sum of its tract accounts.
- This workflow and the data limitations that affect interpretation.

## What the accounts measure

**Population.** The tract quantity is the input `acs_pa.csv` field `total_population_est`, joined to tract boundaries by the 11-digit Census GEOID. The independent county quantity is `county_population.csv` field `population_2024`, filtered to Pennsylvania and joined by the five-digit county GEOID. The inputs do not provide the tract population estimate's reference period or full source/definition metadata; the county field is explicitly labeled 2024. These should therefore be treated as two supplied population accounts, not assumed to be same-vintage measurements.

**Developed land.** The raster contains 30 m cells in EPSG:5070, so a full cell is 900 m² (0.0009 km²). For this account, developed land is interpreted as cells with class codes 21–24 (developed open space, low, medium, and high intensity in the standard NLCD-style coding scheme). The GeoTIFF contains no useful class legend, product name, or reference year in its tags; the class interpretation is code-convention based and the product/vintage cannot be verified from the supplied files. This is classified-cell area, not impervious area, building footprint, or developed population.

## Method

1. Read `tracts_pa.gpkg`, `counties.geojson`, both CSVs, and `landcover_pa.tif`. The tract and county vector layers have EPSG:4326 metadata; the raster is EPSG:5070. Geometries were transformed with `to_crs` for raster operations; no CRS was guessed or assigned. All 3,446 tract and 67 Pennsylvania county geometries passed the input validity check. GEOIDs were zero-padded and checked for uniqueness and full set matches. Every tract GEOID matched exactly one population row; every county matched exactly one independent population row and one tract aggregate.
2. Join tract population estimates to tract geometries by GEOID (one-to-one). Do not sum income or other intensive measures; they are not part of these accounts.
3. Calculate developed-cell counts separately for each tract polygon and each county polygon from the raster, using center-based polygon inclusion (`all_touched=False`). Each included cell is counted once at full 900 m²; boundary cells are not fractionally apportioned. Raster nodata (0) is excluded. This creates independent direct county raster counts rather than deriving county developed land by adding tract area.
4. Sum tract population and tract developed-cell counts by the first five GEOID digits. For each county report signed population residual as `tract_population_sum - independent_county_population_2024`, and its percentage of the county account. Report developed-land residual as `tract_developed_pixel_count - direct_county_developed_pixel_count`, with area and percent of the direct county account. No renormalization or benchmark adjustment was applied.
5. For spatial diagnostics, compare each county polygon to the union of its tract polygons and count developed-cell centers in (a) the tract union outside the county and (b) the county outside the tract union. The geometry-area difference fields are planar EPSG:5070 diagnostics, not estimates of developed land; they include water and differing geographic support.

## Results and material differences

### Population

The tract accounts sum to **13,018,639**; the independent county accounts sum to **13,078,751**. Thus tract minus county is **−60,112 people (−0.46% of the county total)** statewide. County differences are not uniform: Chester is −12,905 (−2.30%), Montgomery −11,617 (−1.32%), York −8,316 (−1.76%), and Cumberland −7,193 (−2.61%); Allegheny is +6,363 (+0.52%) and Philadelphia +5,790 (+0.37%). Pike has the largest absolute percentage difference (−2.81%) among counties. These are not explainable as a single statewide scaling or simple summation error. A different reference period, estimation/source definitions, and possibly geographic/population-universe differences can contribute, but the supplied inputs lack enough metadata to apportion the residual among causes. The original values and signed differences are retained without adjustment.

### Developed land

The direct county account is **17,708.311 km²**; the tract accounts sum to **17,729.557 km²**, a net tract excess of **21.246 km² (0.12% of the county account)**. The small statewide net masks localized differences: Union County is +8.213 km² (+9.84%), Delaware +19.384 km² (+5.87%), Philadelphia −16.470 km² (−4.85%), and Cumberland −12.070 km² (−3.30%).

The pixel diagnostic identifies a support/boundary effect rather than duplicate developed-cell counting: **342,069** developed-cell centers are in the tract union but outside the county polygon, while **318,462** are in the county polygon but outside its tract union. Their difference is the statewide +23,607 cells (+21.246 km²). No developed cell center was counted in multiple tracts (`overlap_excess_pixels` is zero for all counties under this center-inclusion rule). Local differences can still be important where boundaries move across developed areas. The supplied tract and county geometries are not identical partitions. Their aggregate symmetric-difference area is not a land-account residual: for example, Erie tract geometry extends into Lake Erie (the Erie tracts report about 1,966 km² of `AWATER`), while the county polygon excludes much of that water. Only raster cells classified as developed are included in developed-land totals.

## Output fields

### `tract_accounts.csv`

`tract_geoid` and `county_fips` are padded identifiers. `tract_population_est` is the supplied tract population estimate. `developed_pixel_count`, `developed_area_km2`, and `developed_area_acres` are raster-derived. `raster_pixel_count` is the count of non-nodata raster cells included in the tract mask. `ALAND` and `AWATER` are copied from the tract geography file (square metres); they are reference attributes, not denominators for the raster area estimate.

### `county_reconciliation.csv`

`tract_population_sum` and `tract_developed_pixel_count` are sums of the tract file. The `independent_county_population_2024` and `direct_county_developed_pixel_count`/area fields are the separate county accounts. `tract_minus_county_population`, `population_difference_pct_of_county`, `tract_minus_direct_developed_pixels`, `developed_difference_km2`, and `developed_difference_pct_of_direct` are signed comparisons. `tract_only_outside_county_developed_pixels`, `county_only_uncovered_developed_pixels`, and `overlap_excess_pixels` diagnose developed-cell membership. The `*_area_km2`, outside/uncovered, and `symmetric_difference_km2` geometry fields compare polygon coverage; `tract_union_area_km2` and `county_geometry_area_km2` are planar geometry areas and should not be confused with class-derived developed area.

## Validation and limitations

- Input/output key checks: 3,446 unique tract GEOIDs, 67 unique county GEOIDs, complete ID matches, and 27–408 tracts per county. Both delivered tables were reopened and checked for expected row counts and unique identifiers.
- Accounting: tract population sums equal the sum of county tract aggregates; developed pixel counts convert exactly at 900 m² per cell, and the net tract/county pixel discrepancy equals the county-by-county signed residual sum. The outside-minus-gap diagnostics reproduce that residual. No overlapping developed-cell centers were detected across tract masks.
- Spatial method: these are center-in-polygon summaries, not exact fractional boundary-area integration. CRS coordinates were projected to the raster's EPSG:5070; the analysis did not redistribute polygon totals or use area-weighted interpolation.
- Material unresolved inputs: no reference year for the tract population estimates; no verified product, class legend, or date for the raster; and no supplied benchmark metadata explaining the county population universe/vintage. Consequently, population mismatch cannot be attributed uniquely, and developed-land results are conditional on the 21–24 code interpretation. The independent county land account uses the same raster but county rather than tract support, so it tests geographic aggregation consistency, not an independent land-cover source.
- The outputs preserve the supplied estimates and discrepancies; they are not corrected or newly observed census counts. The developed-land comparison should be read as a raster-based estimate at the supplied resolution and geographic supports.

## Reproducibility

Inputs: `acs_pa.csv`, `county_population.csv`, `tracts_pa.gpkg`, `counties.geojson`, and `landcover_pa.tif` in the assigned input directory. Computation used Python with GeoPandas 1.2.0, pandas 2.3.3, and rasterio 1.4.4. All generated files are in the assigned workspace.
'''
(W/'workflow.md').write_text(workflow)
state={
 "objective":"Produce Pennsylvania tract-level and independent countywide population and developed-land accounts, reconcile county totals with tract aggregates, and deliver CSVs plus workflow documentation.",
 "definitions":{
  "population_tract":"acs_pa.csv total_population_est joined by 11-digit tract GEOID; source reference period not supplied.",
  "population_county":"county_population.csv population_2024 filtered to Pennsylvania.",
  "developed_land":"Raster cells coded 21-24, interpreted as NLCD-style developed classes; product/vintage/legend not verified from raster metadata; 30m cells counted center-in-polygon at full 900m2.",
  "support":"2020 Census tract geometries and supplied county polygon geometries; independent zonal cell count at county support vs summed tract accounts."
 },
 "method":"Join population by stable GEOID; calculate raster zonal cell counts independently for tract and county polygons in raster EPSG:5070; aggregate tract accounts by county; retain signed residuals and pixel/geometry coverage diagnostics; no normalization or adjustment.",
 "inputs":[
  {"path":"acs_pa.csv","rows":3446,"key":"GEOID","units":"persons as estimate values","reference_date":"not supplied"},
  {"path":"county_population.csv","rows":442 nationwide; 67 Pennsylvania","key":"GEOID","field":"population_2024","reference_date":"field label 2024; source methodology not supplied"},
  {"path":"tracts_pa.gpkg","rows":3446,"crs":"EPSG:4326","vintage":"not explicitly documented in supplied metadata"},
  {"path":"counties.geojson","rows":442 nationwide; 67 Pennsylvania","crs":"EPSG:4326","vintage":"not explicitly documented in supplied metadata"},
  {"path":"landcover_pa.tif","crs":"EPSG:5070","resolution_m":[30,30],"nodata":0,"classes_used":[21,22,23,24],"date_and_legend":"not supplied in raster tags"}
 ],
 "verified_evidence_and_artifacts":{
  "tract_accounts.csv":{"path":"tract_accounts.csv","rows":3446,"unique_key":"tract_geoid"},
  "county_reconciliation.csv":{"path":"county_reconciliation.csv","rows":67,"unique_key":"county_geoid"},
  "workflow.md":{"path":"workflow.md"}
 },
 "completed_operations":["Inspected file shapes, schemas, CRSs, raster metadata and code histogram.","Verified complete unique GEOID joins across tract population, tract geography, county geography, and PA county population.","Checked tract and county input geometry validity; transformed vectors to EPSG:5070.","Computed center-based developed-cell counts separately on every tract and county geometry.","Aggregated tract estimates by county; computed signed population/land residuals, percentages, and developed-cell boundary diagnostics.","Saved CSV outputs and explanatory workflow; reopened outputs for validation."],
 "summary_results":{"tract_population":13018639,"independent_county_population_2024":13078751,"tract_minus_county_population":-60112,"population_residual_pct_of_county":-0.4596157538,"tract_developed_area_km2":17729.5572,"direct_county_developed_area_km2":17708.3109,"tract_minus_direct_developed_area_km2":21.2463,"developed_residual_pct_of_direct":0.1199793,"tract_only_outside_county_developed_pixels":342069,"county_only_uncovered_developed_pixels":318462,"overlap_excess_developed_pixels":0},
 "unresolved_assumptions":["Tract population estimate vintage/reference period and full population universe are unavailable; county field is labeled 2024.","Land-cover product/version and class legend are absent; codes 21-24 are interpreted using standard NLCD-style conventions.","The tract and county geometry vintages/lineage are not documented; geometry differences, especially water extents, affect zonal support.","Center-based pixel assignment is a raster resolution/boundary approximation; no fractional pixel allocation performed."],
 "validation_gates":{"row_and_key_cardinality":"passed","complete_source_target_geoid_matches":"passed","crs_and_geometry_validity":"passed","statewide_population_and_developed_land_reconciliation":"passed with residuals reported","small_pixel_membership_check":"passed (center rule and pixel area conversion checked)","source vintage and class semantics":"unresolved; disclosed limitation"},
 "next_action":"Deliver artifacts; no external evidence available under offline constraints."
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('wrote workflow and task record')