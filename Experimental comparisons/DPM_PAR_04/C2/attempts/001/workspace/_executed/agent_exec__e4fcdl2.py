import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'; state=json.loads(p.read_text())
state['verified_evidence']['POC_site_assignments']=3
state['verified_evidence']['POC_labels']= ['1','2','4']
state['verified_evidence'].pop('POCs',None)
state['verified_evidence']['site_ids']=3
state['verified_evidence']['rows_passing_both']=2151
state['verified_evidence']['record_rows_2024']=2151
state['verified_evidence']['sample_duration_labels']=['1 HOUR','24-HR BLK AVG']
state['verified_evidence']['rounded_coordinate_keys']=3
state['completed_operations']=["2024 temporal filter","county FIPS and polygon cross-check","site-level aggregation preserving site-specific POC and sample-duration context","identity cardinality comparison at four decimals","count reconciliation assertions"]
state['unresolved_assumptions']=["CSV coordinate CRS is not specified; lat/lon fields are interpreted as geographic coordinates compatible with CRS84 polygon, supported by field semantics and perfect FIPS/polygon selection agreement but not independently documented.","No source history or authoritative registry was supplied; recorded site key is an operational proxy, not definitive proof of continuous physical-site identity.","Extract rows include both 1 HOUR and 24-HR BLK AVG sample-duration labels; per-site row totals are not unique site-days."]
state['validation_gates']={"input_output_row_count_reconciled":True,"site_key_unique_in_results":True,"identifiers_preserve_leading_zeros":True,"county_fips_and_polygon_selection_agree":True,"crs_metadata_for_csv":False,"independent_identity_validation":False}
p.write_text(json.dumps(state,indent=2))
print('state updated')