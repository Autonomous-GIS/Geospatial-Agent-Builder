import os, pathlib, subprocess, sys, pandas as pd, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']);d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--data-dir',str(d),'--output-dir',str(w)],capture_output=True,text=True)
assert r.returncode==0, (r.stdout,r.stderr)
x=pd.read_csv(w/'results.csv')
assert x.loc[0,'covered_area_km2'] <= x.loc[1,'covered_area_km2'] <= x.loc[1,'county_area_km2']
assert len(x)==2 and x.radius_km.tolist()==[5.0,10.0]
print(r.stderr.strip().splitlines()[-3:])
print('csv result rows',len(x),'coverage km2',x.covered_area_km2.tolist(),'pct',x.county_covered_pct.tolist())
print('note words',len((w/'decision_note.md').read_text().split()))
print('deliverables',[(k,(w/k).stat().st_size) for k in ('results.csv','decision_note.md','analysis.py')])