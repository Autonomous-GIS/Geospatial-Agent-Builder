import os, pandas as pd, geopandas as gpd, json
ws=os.environ['AGENT_WORKSPACE']
r=pd.read_csv(os.path.join(ws,'results.csv'))
assert list(r.distance_km)==[5,10]
assert r.covered_area_km2.is_monotonic_increasing
assert (r.covered_area_km2<=r.county_area_km2).all()
assert len(open(os.path.join(ws,'decision_note.md')).read().split())<=400
print(r.to_string(index=False)); print('note_words',len(open(os.path.join(ws,'decision_note.md')).read().split())); print('files', [f for f in ['results.csv','decision_note.md','analysis.py'] if os.path.isfile(os.path.join(ws,f))])