import os, json, pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
for fn in ['travis_clustering_robustness.csv','interpretation.md','skill_task_state.json']:
 p=w/fn
 print(fn,p.exists(),p.stat().st_size if p.exists() else None)
d=pd.read_csv(w/'travis_clustering_robustness.csv',dtype={'GEOID':'string'})
print('CSV cols',d.columns.tolist())
print('n / analyzed / key counts',len(d),int(d.in_analysis.sum()),int(d.queen_fdr_significant.fillna(False).sum()),int(d.knn4_union_fdr_significant.fillna(False).sum()),int(d.same_significant_type_both.fillna(False).sum()),int(d.significant_either.fillna(False).sum()))
print('header+first row')
print(d.head(1).to_string(index=False))
r=(w/'interpretation.md').read_text(); print('report full\n',r)
s=json.loads((w/'skill_task_state.json').read_text()); print('state next_action',s.get('next_action')); print('validation',s.get('validation_gates'))