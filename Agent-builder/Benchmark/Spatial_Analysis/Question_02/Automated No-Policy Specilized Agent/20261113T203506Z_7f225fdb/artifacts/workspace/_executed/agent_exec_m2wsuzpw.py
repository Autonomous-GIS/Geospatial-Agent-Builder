import pandas as pd, os, numpy as np
from scipy.stats import spearmanr,kendalltau
n=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'brooklyn_park_proximity_rankings.csv'))
n=n[n.ntatype.astype(str)=='0'].copy()
for c in n.columns:
 if c.startswith('d_'): n[c]=pd.to_numeric(n[c],errors='coerce')
print('N',len(n))
for scope in ['all_city','brooklyn_only']:
 a=n[f'd_centroid_{scope}_m'];b=n[f'd_inside_point_{scope}_m'];r1=a.rank(method='average');r2=b.rank(method='average')
 print('\n',scope, 'rho',round(spearmanr(a,b).statistic,3),'tau',round(kendalltau(a,b).statistic,3),'median rank diff',(r1-r2).abs().median(),'max',(r1-r2).abs().max(),'within5',int(((r1-r2).abs()<=5).sum()),'zeros',int((a<.01).sum()),int((b<.01).sum()),'median abs dist delta',round((a-b).abs().median(),1),'max dist delta',round((a-b).abs().max(),1))
 print('closest'); print(n.assign(rank=r1).sort_values('rank')[['nta2020','ntaname',f'd_centroid_{scope}_m','rank']].head(8).round(1).to_string(index=False))
 print('farthest'); print(n.assign(rank=r1).sort_values('rank',ascending=False)[['nta2020','ntaname',f'd_centroid_{scope}_m','rank']].head(8).round(1).to_string(index=False))
 tmp=n.assign(rank_c=r1,rank_i=r2,delta=(r1-r2).abs())
 print('deltas'); print(tmp.sort_values('delta',ascending=False)[['nta2020','ntaname',f'd_centroid_{scope}_m',f'd_inside_point_{scope}_m','rank_c','rank_i','delta']].head(8).round(1).to_string(index=False))
for rep in ['centroid','inside_point']:
 a=n[f'd_{rep}_all_city_m'];b=n[f'd_{rep}_brooklyn_only_m']
 print('scope',rep,'identical',np.allclose(a,b),'rho',spearmanr(a,b).statistic,'maxdiff', (a-b).abs().max())