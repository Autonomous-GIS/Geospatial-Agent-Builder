import os, pandas as pd, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
for name in ('road_boundary_audit.csv','audit_note.md','skill_task_state.json'):
 p=w/name; print(name, p.exists(), p.stat().st_size if p.exists() else None)
note=(w/'audit_note.md').read_text()
print('note first lines:', '\n'.join(note.splitlines()[:14]))
df=pd.read_csv(w/'road_boundary_audit.csv',dtype={'LINEARID':'string','county_geoid':'string','mapped_county_geoid':'string','audit_status':'string'})
print('rows',len(df),'county codes',df.county_geoid.nunique(),'all target',df.county_geoid.eq('53033').all())
print('status',df.audit_status.value_counts().to_dict())
print('king>=99pct',int((df.recorded_county_length_share>=.99).sum()),'king>=50pct',int((df.recorded_county_length_share>=.5).sum()),'no king',int((df.recorded_county_intersection_m<=.01).sum()),'coverage<99',int((df.county_union_covered_share<.99).sum()))
print('weighted lengths km',df.road_length_m.sum()/1000,df.recorded_county_intersection_m.sum()/1000,'share',df.recorded_county_intersection_m.sum()/df.road_length_m.sum())