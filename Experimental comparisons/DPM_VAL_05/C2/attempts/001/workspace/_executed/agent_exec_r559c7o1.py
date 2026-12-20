from pathlib import Path
import os,json
ws=Path(os.environ['AGENT_WORKSPACE'])
state={
  'objective':'Validate Harris County, Texas tract geography and ACS poverty/income completeness for tract-level comparison; assess usable record, population and land coverage.',
  'definitions':{'study_county_geoid':'48201','geographic_key':'11-character tract GEOID as string','usable':'one-to-one matched tract with nonnegative median household income estimate, positive poverty universe, and valid below-poverty count not exceeding universe; used consistently for joint poverty/income comparison','land_measure':'tract ALAND in square metres from tract GeoPackage (not polygon area).'},
  'selected_method':'Filter tract geometries and ACS rows to Texas county 201, outer join on string GEOID with one-to-one validation; retain unmatched reasons; distinguish unavailable/null estimates from zero; calculate tract poverty rate only when poverty universe > 0; compare usable to all tract-record population and ALAND; overlay tract union with Harris county outline as a geometry QA check.',
  'required_inputs':[{'path':'AGENT_DATA_DIR/tracts_tx.gpkg','observed':'layer tracts, EPSG:4326; tract polygons and ALAND','date_vintage':'not stated'}, {'path':'AGENT_DATA_DIR/acs_tx.csv','observed':'6,896 Texas tract records; ACS-like estimates, no MOE columns','date_vintage':'not stated'}, {'path':'AGENT_DATA_DIR/counties.geojson','observed':'county outlines EPSG:4326','date_vintage':'not stated'}],
  'verified_evidence':[], 'completed_operations':[], 'unresolved_assumptions':['ACS period and tract vintage are not identified; cross-vintage compatibility cannot be established from inputs.','No ACS margins of error supplied; comparisons cannot be assessed for sampling uncertainty.','Missing income estimates may be geographically/systematically selective.'],
  'validation_gates':['stable full-length GEOID strings','one-to-one join and row-count reconciliation','unmatched keys retained with reason codes','null/sentinel not treated as zero','population and ALAND coverage quantified','geometric validity and county-outline overlap checked'],
  'next_action':'Run analysis.py and verify outputs.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('state initialized',ws)
