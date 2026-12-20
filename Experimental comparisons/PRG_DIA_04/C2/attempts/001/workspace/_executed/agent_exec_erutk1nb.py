import os,pathlib,pandas as pd,json,subprocess
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=W/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
r=pd.read_csv(W/'results.csv')
print('shape/keys',r.shape,r.GEOID.is_unique,'tract rows'); print('aggregates',r[['total_population_est','linked_tract_population_est','relationship_population_est','multiple_link_excess_population_est']].sum().to_dict())
print('counts',r.n_open_hospitals_within_10km.value_counts().sort_index().to_dict(),'nulls',r.isna().sum().to_dict())
print('facility rollup')
from collections import Counter
c=Counter()
for x in r.nearby_facilities.dropna():
 for f in x.split('; '):
  if f: c[f.split(':')[0]]+=1
print(c)
note=(W/'decision_note.md').read_text(); print('note word count',len(note.split())); print(note)
