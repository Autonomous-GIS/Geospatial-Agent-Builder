import os,pathlib,json,pandas as pd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(ws/'acs_integrity_report.csv',dtype='string')
s=json.loads((ws/'audit_summary.json').read_text())
assert len(r)==190
assert set(r.status)=={'REVIEW_SIGNAL','NO_ISSUE_DETECTED','NOT_ASSESSED'}
assert int((r.check_id=='missing_median_household_income').sum())==111 # dataset aggregate + 110 tract rows
assert int((r.check_id=='zero_poverty_universe_positive_population').sum())==6 # aggregate + five tract rows
assert s['verified_results']['csv_rows']==s['verified_results']['geometry_features']==5160
assert s['verified_results']['attribute_only_keys']==s['verified_results']['geometry_only_keys']==0
assert s['verified_results']['missing_median_household_income']==110
assert sum(x['missing_income_tracts'] for x in s['geographic_distribution_of_missing_income'])==110
state=json.loads((ws/'skill_task_state.json').read_text())
state['completed_operations']=['Inventoried both input files and recorded SHA-256 hashes and software versions.','Profiled raw CSV schema, nulls, duplicates, GEOID formats/components, numeric parsing and named count relationships.','Compared literal string GEOID sets and one-to-one coverage; checked tract names and county FIPS against boundary attributes.','Checked boundary CRS, geometry type, missing/empty/invalid geometries; summarized missing-income geography by county.','Created and reopened both deliverables; reconciled report rows and key/missingness totals against source-derived checks.']
state['verified_evidence_artifacts']=['Workspace/acs_integrity_report.csv','Workspace/audit_summary.json','Workspace/skill_task_state.json']
state['unresolved_assumptions']=['ACS product/release/reference period, definitions, universe/units, MOEs and annotations are unavailable; cannot assess statistical uncertainty or interpretation of nulls.','Boundary vintage and expected official Florida tract inventory are unavailable; completeness relative to intended release cannot be established.','110 null median-income estimates and five tracts with positive total population but zero poverty universe require source-specific review; neither is classified as confirmed corruption.']
state['validation_gates']=['PASS: 5,160 rows/features and distinct GEOIDs on both sources; 0 duplicate key rows and 0 unmatched keys.','PASS: provided key components reconstruct CSV GEOID; CSV county code and tract name agree with boundary fields for all matched records.','PASS: no missing, empty, or invalid geometry; EPSG:4326 metadata declared.','PASS: report output parses and row counts reconcile to summarized missingness, distribution and review records.','OPEN: authoritative inventory/vintage, ACS metadata, annotations and MOEs absent; publication interpretation remains conditional.']
state['next_action']='Provide source release/table/variable metadata and ACS annotations/MOEs, verify against the intended official tract inventory/vintage, and resolve missing/zero-universe review records before publication.'
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('validation passed; report rows',len(r),'status',r.status.value_counts().to_dict(),'summary checks',len(s['verified_results']))
for f in ['acs_integrity_report.csv','audit_summary.json','skill_task_state.json']:
 p=ws/f; print(f,p.stat().st_size)
