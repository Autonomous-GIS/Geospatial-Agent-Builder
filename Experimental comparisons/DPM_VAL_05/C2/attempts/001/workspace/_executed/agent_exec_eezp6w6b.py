import os,runpy,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
runpy.run_path(str(ws/'analysis.py'),run_name='__main__')
p=ws/'skill_task_state.json'; d=json.loads(p.read_text())
d['verified_evidence']=[
 {'artifact':'validated_tracts.gpkg','observations':'1,115 Harris tract features; EPSG:4326; 1,115 unique string GEOIDs; 1,102 jointly usable; valid geometries; includes poverty_rate_est and availability/status flags.'},
 {'artifact':'coverage_audit.csv','observations':'1,115 row-level audit records; all matched; no unmatched geometry or ACS-only GEOIDs; 13 exclusion reasons preserved (8 income unavailable, 5 income unavailable plus zero poverty universe).'},
 {'artifact':'decision_note.md','observations':'331 words; population coverage 99.56%; poverty-universe coverage 99.72%; tract ALAND coverage 97.25%; union overlap of county outline 98.10%, 26.94 km2 outside.'}]
d['completed_operations']=['Filtered both datasets by Harris FIPS 48201; retained 11-character GEOIDs as strings.','Validated key composition, uniqueness and one-to-one outer join; reconciliation: 1,115 geometry rows and 1,115 ACS records, all matched.','Parsed estimates without converting blank values to zero; tested poverty counts/universes; calculated poverty rates only for positive denominators.','Computed usable-unit, population, poverty-universe and ALAND representation; wrote GIS, audit CSV, decision note, and reproducible analysis script.','Validated output feature/row counts, uniqueness, CRS, geometry validity and decision-note length; reran script after final cleanup.']
d['unresolved_assumptions']=['ACS period/vintage and tract polygon vintage are not identified; cross-vintage compatibility cannot be established from inputs.','No ACS margins of error supplied; comparisons cannot be assessed for sampling uncertainty.','The reason and spatial pattern of missing income estimates are unknown; exclusions may be selective.','County-outline/tract union area mismatch is a geometry QA signal, not a direct measure of missing land, because water and vintage/linework differences are unspecified.']
d['next_action']='No further computation possible from provided inputs; use only with stated limitations.'
p.write_text(json.dumps(d,indent=2))
print('state updated')