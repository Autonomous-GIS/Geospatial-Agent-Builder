import os, pandas as pd, numpy as np
W=os.environ['AGENT_WORKSPACE']
wf='''# Pennsylvania tract and county population / developed-land accounts

## Deliverables

- `tract_accounts.csv`: one row per Pennsylvania census tract (3,446 rows).
- `county_reconciliation.csv`: one row per Pennsylvania county (67 rows), with county-level population and developed-land accounts produced independently from the tract aggregation, plus differences.
- This workflow and its assumptions.

## Inputs and keys

Read-only inputs used: `acs_pa.csv`, `tracts_pa.gpkg`, `county_population.csv`, `counties.geojson`, and `landcover_pa.tif`. Tract GEOID (11-digit) joined ACS values one-to-one to tract boundaries (all 3,446 matched). County GEOID (5-digit) selected Pennsylvania (`STATEFP`/state FIPS 42) and joined county population one-to-one to county boundaries (all 67 matched). Tracts were grouped to counties using the first five GEOID digits. No records were dropped for missing population or geometry; input checks found no null ACS population and the supplied geometries were nonempty and valid.

## Population accounting

- Tract population is `total_population_est` from `acs_pa.csv`, retained as `population_acs_est` and summed by county in `county_reconciliation.csv` as `tract_population`.
- The independent county value is `population_2024` from `county_population.csv`.
- Population difference is tract aggregate minus independent county value; percentage difference uses the independent county value as denominator. These are separate estimates, not a mass-preserving crosswalk. The ACS file does not state its estimate period in its fields, whereas the county file explicitly says 2024; differences can therefore reflect time period, source/method, sampling/estimation, and boundary/support differences. No adjustment was applied to force agreement.

## Developed-land accounting

- `landcover_pa.tif` is categorical, 30 m, EPSG:5070. Developed classes were taken to be codes 21, 22, 23, and 24 (NLCD developed open space / low-, medium-, and high-intensity developed). Code 0 was treated as NoData/non-landcover, not as a land-cover class.
- Reprojected tract and county boundaries to the raster CRS. Independently for each set of polygons, assigned raster cells by cell-center inclusion (`all_touched=False`; cells whose centers fall on a boundary follow rasterization's deterministic edge rule). Counted cells in classes 21–24. One pixel is 900 m², so developed area is `pixels × 900 / 1,000,000` km² (`pixels × 0.09` hectares). These are raster-based estimates, not surveyed land area or fractional-cell estimates.
- Tract accounts use tract polygons; county accounts use the separate county polygons. County tract sums were not substituted for independent county rasterization. County difference is tract aggregate minus county raster account; percent difference uses the county account as denominator.
- The land measure is an extensive area tally. No population-weighted/dasymetric allocation was used.

## QA and reconciliation results

- Outputs contain 3,446 unique tracts and 67 unique counties; all tract/county key joins completed. Tract and county inputs and raster share a valid analysis CRS after transformation; area conversion uses the raster's projected metre grid.
- Tract population sum: **13,018,639**; independent 2024 county population sum: **13,078,751**; difference: **−60,112 (−0.46%)**.
- Tract developed land sum: **17,729.5572 km²**; independent county raster sum: **17,708.3109 km²**; difference: **+21.2463 km² (+0.12%)**. This near statewide agreement should not be read as exact local agreement: county differences vary. For example, tract-developed land is 8.2134 km² (9.84%) higher in Union County; it is 16.4700 km² (4.85%) lower in Philadelphia County. The greatest absolute population shortfall is Chester County (−12,905, −2.30%); Montgomery is −11,617 (−1.32%).
- Independent rasterization also shows edge/support differences: every county has a nonzero tract-minus-county developed pixel difference. The tract and county boundary unions have a projected symmetric-difference area of approximately **2,138.7 km²** (about 2,014.0 km² of tract-union area outside the county union and 124.8 km² county-union area outside the tract union). Although provided tract ALAND sum and county CENSUSAREA sum are close (about 115,881.5 vs 115,883.1 km²), the actual supplied polygon geometries do not spatially coincide. Thus local land discrepancies can reflect boundary representation/coverage as well as cell-center edge assignment. Boundary vintage/generalization metadata are not supplied, so a more specific cause cannot be established from these files alone.

## Output field guide

`tract_accounts.csv`: `GEOID`, `county_geoid`, `tract_name`, Census `census_land_area_m2` / `census_water_area_m2`, `population_acs_est`, `developed_pixels_30m`, `developed_land_km2`, and `developed_land_ha`.

`county_reconciliation.csv`: county key/name; `population_2024`; independent county developed pixels, area, and all rasterized cells; tract count and tract aggregates; tract-minus-county population and developed-land differences and percentages; and the developed-pixel difference. Positive differences mean the tract aggregate is greater. Rounded values in this document are for readability; CSV values retain the calculated precision.

## Limitations

Population estimates have different provenance/period labels, so population deltas are not necessarily errors. Developed-area totals are categorical 30 m pixel-center estimates; class definitions and cell size constrain their precision. Separate tract and county polygon sets visibly disagree spatially. For tighter spatial reconciliation, use same-vintage authoritative boundaries, document a common boundary crosswalk, and/or evaluate fractional-cell intersections; do not silently rescale totals or equate local discrepancies with actual land-cover change.
'''
open(os.path.join(W,'workflow.md'),'w').write(wf)
for f in ['tract_accounts.csv','county_reconciliation.csv','workflow.md']:
 p=os.path.join(W,f);print(f,os.path.getsize(p))
# consistency validations
tr=pd.read_csv(os.path.join(W,'tract_accounts.csv')); co=pd.read_csv(os.path.join(W,'county_reconciliation.csv'))
assert len(tr)==3446 and tr.GEOID.nunique()==3446
assert len(co)==67 and co.county_geoid.nunique()==67
assert np.isclose(co.tract_population.sum(),tr.population_acs_est.sum())
assert np.isclose(co.tract_developed_land_km2.sum(),tr.developed_land_km2.sum())
assert np.isclose(co.developed_land_difference_km2_tract_minus_county.sum(),co.tract_developed_land_km2.sum()-co.independent_developed_land_km2.sum())
print('validated totals; sizes:',len(tr),len(co))