import os, subprocess, pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run(['python',str(W/'analysis.py')],capture_output=True,text=True,cwd=W); print('exit',p.returncode); print(p.stdout); print(p.stderr[:4000])
if p.returncode==0:
 import pandas as pd
 r=pd.read_csv(W/'results.csv'); print('rows',len(r),'columns',r.columns.tolist()); print('totals',r[['total_population_est','linked_tract_population_est','relationship_population_est','multiple_link_excess_population_est']].sum().to_dict()); print(r[r.n_open_hospitals_within_10km>0][['GEOID','n_open_hospitals_within_10km','nearby_facilities']].head(4).to_string(index=False))