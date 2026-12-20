import os, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County tract poverty–developed land association

**Result.** Across 40 Centre County census tracts with a positive poverty-universe denominator and valid land-cover data, estimated poverty rate and developed-land share have a positive Spearman rank correlation (**ρ = 0.509**; nominal two-sided *p* = 0.00079). This describes a moderate positive monotonic association among tract summaries; it is not an individual-level relationship or a causal effect. The nominal p-value does not account for spatial dependence or uncertainty in the source estimates.

**Coverage and measures.** All 41 Centre County tract IDs matched between the geometry and ACS table; all 41 had valid raster pixels. Poverty data were usable for 40/41 tracts: one tract has a zero poverty-universe estimate, so its rate is undefined. Thus the paired analysis covers 40/41 tracts (97.6%). Pixel-center raster coverage was 99.625%–100.247% (median 99.997%) of tract polygon area; small departures from 100% reflect discrete pixel inclusion and area comparison. Poverty rate is `below_poverty_est / poverty_universe_est`. Primary developed-land share is classes 21–24 divided by valid non-water pixels (code 11 excluded), using pixel centers inside each tract. As a denominator sensitivity, using all valid mapped pixels including water yielded the same rounded Spearman ρ (0.509).

**Important limits.** The raster has no supplied legend or acquisition date; codes 11 and 21–24 are interpreted as standard NLCD open-water and developed classes, respectively, and this taxonomy is unverified from the inputs. The ACS table has no supplied reference period or margins of error, so temporal alignment and estimate precision cannot be assessed. Two usable poverty rates have small universes (20 and 55), making them especially uncertain. The inputs do not support resident-level exposure, causal claims, or spatially adjusted inference.

`tract_results.csv` preserves one row per tract, source estimates, denominators, pixel counts, coverage, and matching/status fields. `analysis.py` reproduces the overlay and statistic from the read-only inputs.
'''
(ws/'decision_note.md').write_text(note)
state={
 'objective':'Quantify Centre County, PA tract-level association between estimated poverty rate and developed-land share; produce tract_results.csv, decision_note.md, analysis.py.',
 'definitions':{
  'unit':'Census tract, GEOID prefix 42027; 41 tracts.',
  'poverty_rate':'100 * below_poverty_est / poverty_universe_est; undefined when universe is zero.',
  'developed_land_share':'100 * raster pixel-center counts in classes 21-24 / valid non-water pixels (class 11 excluded); assumed standard NLCD codes, input legend absent.',
  'raster_coverage':'valid raster pixel area / projected tract polygon area; EPSG:5070 and 30m equal-area grid.'},
 'selected_method':'Descriptive Spearman rank correlation for complete tract-level pairs. Raster aggregation uses rasterio.mask, all_touched=False, masked NoData; stable GEOID merges.',
 'inputs':[
  {'path':'acs_pa.csv','provided_fields':['poverty_universe_est','below_poverty_est','GEOID'],'reference_period':'not supplied','units':'estimated counts'},
  {'path':'tracts_pa.gpkg','crs':'EPSG:4326','geography':'Pennsylvania census tracts; Centre selected from GEOID 42027'},
  {'path':'landcover_pa.tif','crs':'EPSG:5070','pixel_size':'30 m','nodata':0,'date':'not supplied','class legend':'not supplied; standard NLCD class interpretation is assumption'}],
 'verified_evidence_artifacts':{
  'outputs':['tract_results.csv','decision_note.md','analysis.py'],
  'analysis':'40 complete pairs of 41 tracts; Spearman rho 0.509484; nominal two-sided p 0.000785746; no unmatched ACS or tract IDs; valid raster pixels in all 41.',
  'raster_coverage_pct_min_median_max':[99.625,99.997,100.247],
  'independent_spot_check':'Recomputed a tract via geometry_window + geometry_mask: pixel count, developed count and water count exactly matched results table.'},
 'completed_operations':['Audited source columns, CRS, geometry validity, IDs, raster nodata/resolution/class code inventory.','Computed pixel-center zonal counts and defined land share; joined ACS values by GEOID.','Computed Spearman statistic and nominal p-value; checked coverage, missingness, denominator arithmetic and an independent tract spot check.'],
 'unresolved_assumptions':['Raster codes interpreted using standard NLCD classes; no supplied legend validates these meanings.','Raster acquisition date, ACS reference period and ACS margins of error unavailable.','No spatial-dependence adjustment; report is descriptive.'],
 'validation_gates':{'IDs':'41 unique matched tracts; no unmatched table/geography keys.','geometry':'valid non-empty Centre tract geometries, 41/41.','raster':'explicit nodata=0; CRS EPSG:5070, 30m; valid data for all tracts.','shares':'developed counts <= valid nonwater counts; output share arithmetic reconciled.','independent_check':'one tract independently re-masked and count totals matched exactly.'},
 'next_action':'Deliver artifacts; for inferential claims, obtain authoritative raster legend/acquisition metadata and ACS period/MOEs, then assess spatial dependence and estimate uncertainty.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('note words',len(note.split()),'files')
for f in ['tract_results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=ws/f; print(f,p.exists(),p.stat().st_size)
