import os, numpy as np, pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'travis_clustering_robustness.csv'
d=pd.read_csv(p,dtype={'GEOID':'string'})
cond=[d.same_significant_type_both, d.significant_both, d.queen_fdr_significant, d.knn4_union_fdr_significant]
choices=[d.queen_quadrant.map(lambda x: f'Robust {x}'), 'Significant both; quadrant differs', 'Queen only', '4-NN only']
d['robust_local_result']=np.select(cond,choices,default='Not significant in either')
d.to_csv(p,index=False,float_format='%.8g')
# Final audit
x=pd.read_csv(p,dtype={'GEOID':'string'})
print(x['robust_local_result'].value_counts(dropna=False).to_dict())
print(x.loc[x.same_significant_type_both,['GEOID','robust_local_result']].head(8).to_string(index=False))
assert len(x)==290 and x.GEOID.nunique()==290
assert (x.loc[x.same_significant_type_both,'robust_local_result']==x.loc[x.same_significant_type_both,'queen_quadrant'].map(lambda z:'Robust '+z)).all()
print('csv corrected and validated')