from pathlib import Path
import os, json
w=Path(os.environ['AGENT_WORKSPACE']);
w.mkdir(parents=True,exist_ok=True)
state={
  'objective':'Compare recorded hospital-bed-per-resident rates across Florida counties under facility status eligibility and unknown-capacity treatments.',
  'definitions':{'population':'2024 county population from county_population.csv; Florida counties (state FIPS 12), 67 counties.', 'rate':'Recorded known beds per 1,000 county residents; county assignment follows hospital county_fips matched to population GEOID.', 'status_scenarios':['all status records','OPEN only'], 'unknown_capacity':'Unknown is kept missing in the primary recorded-known-capacity measure; a state-median fill is only an explicitly hypothetical stress test, not a validated estimate.'},
  'selected_method':'Filter hospital records to state FL; independently aggregate by county for all statuses and OPEN-only. Count positive/zero/unknown beds; sum known beds; compute per-1,000 rates. Reconcile to county population, compare ranks and provide median-fill arithmetic stress test.',
  'required_inputs':[{'path':'input/hospitals.csv','date':'not provided','units':'facility records; beds','provenance':'user-supplied local input'}, {'path':'input/county_population.csv','date':'2024 population, per filename/field','units':'residents','provenance':'user-supplied local input'}, {'path':'input/counties.geojson','date':'not provided','units':'county polygons','provenance':'user-supplied local input'}],
  'verified_evidence':[], 'completed_operations':[], 'unresolved_assumptions':['Source date and completeness of the facility inventory are not provided.','County attribution does not account for residents using facilities across county boundaries.','OPEN is accepted as a dataset status category, not independently verified current operating licensure.','No external bed registry/model is available to support imputing unknown counts.'],
  'validation_gates':['Check Florida county population coverage and join uniqueness.','Check facility record uniqueness and bed values; keep unknown distinct from zero.','Reconcile facility and bed totals by status; check output county count and finite rates.'],
  'next_action':'Generate reproducible analysis.py, county results.csv, decision_note.md; rerun and validate outputs.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
