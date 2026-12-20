import os, pathlib, subprocess, sys, pandas as pd, json, geopandas as gpd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--data-dir',str(d),'--output-dir',str(w)],capture_output=True,text=True)
print('return',r.returncode)
print(r.stdout)
print(r.stderr)
assert r.returncode==0
res=pd.read_csv(w/'results.csv')
assert list(res.radius_km)==[5,10]
assert res.covered_area_km2.is_monotonic_increasing
assert (res.covered_area_km2<=res.county_area_km2).all()
assert (res.open_facilities_within_radius==21).all()
print('outputs:',[(p.name,p.stat().st_size) for p in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])
print('decision note words',len((w/'decision_note.md').read_text().split()))
