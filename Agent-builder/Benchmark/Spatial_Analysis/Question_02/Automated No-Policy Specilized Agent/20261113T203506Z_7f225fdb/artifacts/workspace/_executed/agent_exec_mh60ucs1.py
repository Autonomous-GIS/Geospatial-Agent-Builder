import geopandas as gpd, os, pandas as pd, numpy as np, json
from scipy.stats import spearmanr,kendalltau
n=gpd.read_file(os.path.join(os.environ['AGENT_WORKSPACE'],'brooklyn_park_proximity_rankings.csv'))
# redo selective residential NTA stats from saved computed distances
n=n[n.ntatype.astype(str)=='0'].copy()
print('N',len(n))
for scope in ['all_city','brooklyn_only']:
 a=n[f'd_centroid_{scope}_m'];b=n[f'd_inside_point_{scope}_m']; r1=a.rank(method='average');r2=b.rank(method='average')
 print(scope, 'rho',spearmanr(a,b).statistic,'tau',kendalltau(a,b).statistic,'median rank diff',(r1-r2).abs().median(),'max',(r1-r2).abs().max(),'within5',((r1-r2).abs()<=5).sum(),'zeros',sum(a<.01),sum(b<.01),'median abs dist delta',(a-b).abs().median(),'max dist delta',(a-b).abs().max())
 print('nearest centroid')
 print(n.assign(rank=r1).sort_values('rank')[['nta2020','ntaname',f'd_centroid_{scope}_m','rank']].head(10).round(1).to_string(index=False))
 print('farthest centroid')
 print(n.assign(rank=r1).sort_values('rank',ascending=False)[['nta2020','ntaname',f'd_centroid_{scope}_m','rank']].head(10).round(1).to_string(index=False))
 tmp=n.assign(rank_c=r1,rank_i=r2,delta=(r1-r2).abs())
 print('biggest deltas')
 print(tmp.sort_values('delta',ascending=False)[['nta2020','ntaname',f'd_centroid_{scope}_m',f'd_inside_point_{scope}_m','rank_c','rank_i','delta']].head(8).round(1).to_string(index=False))
# pairwise compare all city vs brooklyn within each rep for residential
for rep in ['centroid','inside_point']:
 a=n[f'd_{rep}_all_city_m'];b=n[f'd_{rep}_brooklyn_only_m']
 print('scope',rep,'identical distances',np.allclose(a,b), 'rho',spearmanr(a,b).statistic,'maxdiffm',(a-b).abs().max())