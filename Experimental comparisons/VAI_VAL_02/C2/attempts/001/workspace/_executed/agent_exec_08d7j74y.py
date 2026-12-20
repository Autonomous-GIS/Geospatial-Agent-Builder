import os, numpy as np, pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'travis_clustering_robustness.csv'
d=pd.read_csv(p,dtype={'GEOID':'string'})
cond=[d[c].fillna(False).to_numpy(dtype=bool) for c in ['same_significant_type_both','significant_both','queen_fdr_significant','knn4_union_fdr_significant']]
choices=[d.queen_quadrant.map(lambda x: f'Robust {x}').to_numpy(), np.full(len(d),'Significant both; quadrant differs'), np.full(len(d),'Queen only'), np.full(len(d),'4-NN only')]
d['robust_local_result']=np.select(cond,choices,default='Not significant in either')
d.to_csv(p,index=False,float_format='%.8g')
x=pd.read_csv(p,dtype={'GEOID':'string'})
print(x['robust_local_result'].value_counts(dropna=False).to_dict())
assert len(x)==290 and x.GEOID.nunique()==290
mask=x.same_significant_type_both.astype(bool)
assert (x.loc[mask,'robust_local_result']==x.loc[mask,'queen_quadrant'].map(lambda z:'Robust '+z)).all()
print('CSV corrected and validated')