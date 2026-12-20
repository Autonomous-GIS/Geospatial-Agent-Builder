import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
state={
 'objective':'Audit eligibility for tract-level income comparison across every Pinal County, Arizona tract; report eligible/excluded counts, population and land area; deliver results.csv, decision_note.md (<=400 words), analysis.py.',
 'definitions':{'universe':'GPKG layer tracts, STATEFP=04 and COUNTYFP=021; 95 unique tract GEOIDs','eligibility':'joined median_household_income_usd_est is finite and nonnegative; no sentinel/zero recoding','population':'ACS total_population_est summed by tract class','land_area':'source ALAND assumed square metres, converted to km2; excludes water area'},
 'inputs':[{'path':'input/tracts_az.gpkg','observed':'1765 records, layer tracts; EPSG:4326; Pinal 95 features; all 95 geometries non-null, nonempty, valid; ALAND present'}, {'path':'input/acs_az.csv','observed':'1765 rows; unique GEOIDs; 9 columns; total_population_est complete; median_household_income_usd_est has 39 nulls statewide; Pinal has 1 null'}],
 'method':'One-to-one left join of spatially defined Pinal tract universe to ACS table using GEOID; field-level eligibility test; sum tract population and source ALAND for eligible/excluded classes; no imputation.',
 'evidence_artifacts':['results.csv','decision_note.md','analysis.py'],
 'completed_operations':['Inspected input schemas, CRS, row counts, key uniqueness, null counts, geometry quality, Pinal join and missing income row.','Ran analysis.py successfully. Reconciled eligible+excluded counts, population and land area. Output contains 95 rows, 94 eligible and 1 excluded.'],
 'verified_results':{'eligible_tracts':94,'excluded_tracts':1,'total_tracts':95,'eligible_population_est':465438,'excluded_population_est':3568,'total_population_est':469006,'eligible_ALAND_m2':13898807456,'excluded_ALAND_m2':822139,'total_ALAND_m2':13899629595,'eligible_tract_coverage_pct':98.9474,'eligible_population_proxy_pct':99.2392,'eligible_land_area_pct':99.9941,'excluded_GEOID':'04021000903'},
 'unresolved_assumptions':['Input provides no stated ACS vintage/source, estimate margins, collection design or target comparison definition.','ALAND assumed square metres based on standard TIGER/GIS convention; area reported as land area, not water-inclusive area.','Population-weighted coverage is a proxy based on tract population estimates, not direct individual-level income observation coverage.'],
 'validation_gates':['Join uniqueness and row count checked; all Pinal tract geometries valid/nonempty/non-null.','Count, population and land area partitions reconcile; the 95-row output has one explicit missing-income exclusion.','Decision note is 272 whitespace-delimited words, within 400-word limit.'],
 'next_action':'Deliver artifacts and state that coverage is descriptive and conditional on supplied inputs.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print(ws/'skill_task_state.json')