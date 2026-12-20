from pathlib import Path
import os,pandas as pd
W=Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(W/'results.csv',dtype={'county_fips':str}); n=(W/'decision_note.md').read_text()
assert len(r)==3 and r.county_fips.tolist()==['04013','04021','04019']
assert len(n.split())<=400
assert 'every OPEN row regardless of listed facility type' in n
print('final validation ok; note words',len(n.split()),'CSV shape',r.shape)
print(r[['county','open_hospitals_recorded','mapped_road_length_km_clipped','open_hospitals_per_100k_population','road_km_per_1000_population','road_km_per_sq_km_land']].to_string(index=False))
print('deliverables',[(x,(W/x).stat().st_size) for x in ['results.csv','decision_note.md','analysis.py']])