import json, os, pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
state={
  'objective':'Prepare a King County, Washington tract-level income dataset by joining supplied ACS estimates to supplied tract geography; identify unavailable/uncertain income values and tract/population eligibility.',
  'definitions':{
    'geographic_universe':'495 unique King County tract GEOIDs present in supplied tracts_wa.gpkg after state 53/county 033 filtering; operational universe only, not independently verified official expected-ID set.',
    'income_available':'median_household_income_usd_est parses as numeric and is non-null; zero, if present, remains a value.',
    'exact_income_comparison_eligible':'income available and not raw numeric 250001. 250001 is excluded conservatively because source semantics are undocumented; not asserted to be a confirmed sentinel.',
    'population':'sum of total_population_est across eligible tracts; resident coverage indicator, not the household universe underlying median household income.'},
  'selected_method':'One-to-one GEOID outer audit (IDs retained as strings), county scope filtering, numeric/status profile, separately validated tract geometry, retain all King geography rows and export source polygons as WKT EPSG:4326.',
  'required_inputs':[
    {'path':'AGENT_DATA_DIR/acs_wa.csv','kind':'ACS estimate table','date_period_vintage':'not supplied in file metadata','units':'income USD, population estimates; estimates not externally verified'},
    {'path':'AGENT_DATA_DIR/tracts_wa.gpkg','layer':'tracts','kind':'tract geography','vintage':'not supplied','CRS':'EPSG:4326'}],
  'verified_evidence':{
    'csv_rows':1784,'csv_geoid_unique':1784,'king_county_acs_rows':495,'king_geo_rows':495,
    'joined_rows':495,'matched':495,'left_only':0,'right_only':0,
    'missing_income_county_king':2,'missing_income_tract_ids':['53033011802','53033990100'],
    'raw_250001_count_king':20,'available_value_tracts':493,'available_value_population_est':2282004,
    'exact_comparison_tracts_conservative':473,'exact_comparison_population_est_conservative':2193603,
    'supplied_king_population_est':2287171,
    'geometry_null_empty_invalid':{'null':0,'empty':0,'invalid':0},
    'geometry_crs':'EPSG:4326','output_csv_rows':495,
    'decision_note_word_count':283,
    'output_paths':['results.csv','decision_note.md','analysis.py']},
  'completed_operations':['Inspected source schemas and available metadata','Profiled King County records and raw income value states','Audited GEOID match/cardinality in both directions','Checked geometry CRS/null/empty/validity','Created row-level eligibility flags, joined CSV with geometry WKT, bounded decision note','Executed analysis.py and validated output rows, exception IDs, and report word limit'],
  'unresolved_assumptions':['ACS table/product/reference period and annotation documentation absent','Geography vintage and independently authoritative eligible tract list absent','Meaning of income value 250001 unverified; exact comparison eligibility excludes it conditionally'],
  'validation_gates':{'unique_nonnull_keys':True,'one_to_one_join':True,'no_unmatched_keys':True,'rates_within_0_1':True,'geometry_valid':True,'row_level_exceptions_reconciled':True,'output_reread_and_checked':True,'decision_note_under_400_words':True},
  'next_action':'Deliver files; metadata confirmation is required before interpreting 250001 as an exact value or claiming vintage-specific official completeness.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print('state saved bytes', (ws/'skill_task_state.json').stat().st_size)
