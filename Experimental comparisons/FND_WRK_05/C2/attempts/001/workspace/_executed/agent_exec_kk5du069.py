from pathlib import Path
import os, json, pandas as pd
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'skill_task_state.json'; s=json.loads(p.read_text())
s['unresolved_assumptions']=["Input inventory does not specify full data vintage or road/hospital inventory completeness; results describe supplied records only.","OPEN counts include all listed facility types, not an acute-care-only subset; beds may be missing and reported totals are not staffed/available capacity.","One OPEN hospital point disagrees with supplied county FIPS; counts retain FIPS assignment and flag location mismatch.","Road centerline length does not establish network connectivity, traffic capacity, travel reliability, or accessibility."]
s['next_action']='Artifacts validated and ready for delivery.'
p.write_text(json.dumps(s,indent=2))
r=pd.read_csv(W/'results.csv',dtype={'county_fips':str}); n=(W/'decision_note.md').read_text()
assert len(r)==3 and r.county_fips.tolist()==['04013','04021','04019']
assert len(n.split())<=400
assert 'all listed facility types' in n
print('final validation ok; note words',len(n.split()),'CSV shape',r.shape)
print(r[['county','open_hospitals_recorded','mapped_road_length_km_clipped','open_hospitals_per_100k_population','road_km_per_1000_population','road_km_per_sq_km_land']].to_string(index=False))