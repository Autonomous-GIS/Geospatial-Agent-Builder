# compact additional diagnostic summaries
import geopandas as gpd, pandas as pd, os, numpy as np
from scipy.stats import spearmanr
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(p); fl=g[g.STATEFP=='12'].to_crs('EPSG:3086')
# recompute scores/ranks quickly
import math, shapely
def m(x):
 a=x.area; p=x.length; h=x.convex_hull.area/a
 r=x.minimum_rotated_rectangle; c=list(r.exterior.coords); l=sorted([math.hypot(c[i+1][0]-c[i][0],c[i+1][1]-c[i][1]) for i in range(4)],reverse=True)
 return [p*p/(4*math.pi*a),h,l[0]/l[1],shapely.minimum_bounding_circle(x).area/a]
arr=np.array([m(x) for x in fl.geometry]); names=fl.NAME.tolist(); ranks=pd.DataFrame({f'm{i}':pd.Series(arr[:,i]).rank(ascending=False) for i in range(4)})
for i in range(4):
 for j in range(i+1,4):
  print(i,j,round(spearmanr(ranks.iloc[:,i],ranks.iloc[:,j]).statistic,3),len(set(np.where(ranks.iloc[:,i]<=17)[0])&set(np.where(ranks.iloc[:,j]<=17)[0])))
print('Avg off-diag', (ranks.corr(method='spearman').values[np.triu_indices(4,1)]).mean())
print('simplified scores rankcorr')
base=pd.Series(arr[:,0]).rank(ascending=False)
for tol in [250,1000]:
 vals=pd.Series([m(x.simplify(tol,preserve_topology=True))[0] for x in fl.geometry])
 rr=vals.rank(ascending=False)
 print(tol,spearmanr(base,rr).statistic, (base-rr).abs().max(),sum(base==rr))