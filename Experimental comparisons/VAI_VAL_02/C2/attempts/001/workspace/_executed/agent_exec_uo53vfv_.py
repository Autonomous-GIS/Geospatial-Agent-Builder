import pandas as pd, json, os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
c=pd.read_csv(w/'travis_clustering_robustness.csv',dtype={'GEOID':'string'})
print('shape',c.shape,'ids',c.GEOID.nunique(),'analysis',c.in_analysis.sum(),'excluded',c.loc[~c.in_analysis,['GEOID','poverty_universe_est','exclusion_reason']].to_dict('records'))
print('queen sig',c.queen_fdr_significant.sum(),'knn sig',c.knn4_union_fdr_significant.sum(),'both same',c.same_significant_type_both.sum(),'either',c.significant_either.sum())
r=(w/'interpretation.md').read_text(); print('report size',len(r)); print(r[:2500]); print('---tail---');print(r[-1000:])
state=json.loads((w/'skill_task_state.json').read_text()); print('state artifact paths',state['evidence_artifacts'])
assert len(c)==290 and c.GEOID.nunique()==290 and c.in_analysis.sum()==289
assert c.loc[~c.in_analysis,'GEOID'].tolist()==['48453980000']
assert c.queen_fdr_significant.sum()==30 and c.knn4_union_fdr_significant.sum()==19
assert c.same_significant_type_both.sum()==16 and c.significant_either.sum()==33
assert 'Queen-only FDR-significant cases: 14; KNN-union-only: 3.' in r
print('ALL CHECKS PASSED')