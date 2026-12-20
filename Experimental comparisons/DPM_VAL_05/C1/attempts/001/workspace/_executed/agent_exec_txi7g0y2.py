import os, geopandas as gpd, pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']);g=gpd.read_file(w/'validated_tracts.gpkg');a=pd.read_csv(w/'coverage_audit.csv')
assert len(g)==1115 and g.GEOID.nunique()==1115 and g.geometry.is_valid.all()
assert int(g.usable_both.sum())==1102
assert abs(a.loc[a.category=='USABLE_FOR_BOTH_COMPARISONS','population_share_pct'].iloc[0]-99.5588949266)<1e-5
assert int(a.loc[a.category=='UNMATCHED_GEOMETRY','tract_count'].iloc[0])==0
assert int(a.loc[a.category=='ACS_RECORDS_WITHOUT_TRACT_GEOMETRY','tract_count'].iloc[0])==0
print('final checks OK; shares (%):',a.loc[a.category=='USABLE_FOR_BOTH_COMPARISONS',['tract_share_pct','population_share_pct','land_area_share_pct']].iloc[0].to_dict())
# Restore updated state after reproducibility run
p=w/'skill_task_state.json';s=json.loads(p.read_text());s['completed_operations'].append('Re-ran analysis.py and independently checked GeoPackage cardinality/validity and audit coverage totals.')
s['validation_gates'].update({'coverage_audit_written':True,'decision_note_under_400_words':len((w/'decision_note.md').read_text().split())<400,'analysis_script_written':True,'validated_geopackage_written':True,'output_geopackage_1115_unique_valid_geometries':bool(len(g)==1115 and g.GEOID.nunique()==1115 and g.geometry.is_valid.all())})
s['next_action']='No further computation pending; interpret outputs subject to missing ACS vintage and margin-of-error metadata.'
p.write_text(json.dumps(s,indent=2))
