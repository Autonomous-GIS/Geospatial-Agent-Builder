import geopandas as gpd,pandas as pd,numpy as np, os, json
from pathlib import Path
from scipy.spatial import cKDTree
from shapely.geometry import Polygon
b=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(b/'tracts_az.gpkg'); a=pd.read_csv(b/'acs_az.csv',dtype={'GEOID':str}); h=pd.read_csv(b/'hospitals.csv')
p=g[g.COUNTYFP.eq('021')].copy().merge(a,on='GEOID',how='left',validate='one_to_one')
print('join missing rows',p.total_population_est.isna().sum(),'joined',len(p))
p['poverty_rate']=p.below_poverty_est/p.poverty_universe_est
print('rate quantiles',p.poverty_rate.quantile([.5,.667,.7,.75,.8,.9]).to_dict())
# projected nearest distance of centroid to valid open AZ facilities
pr=p.to_crs(26912); hp=h[h.status.str.upper().eq('OPEN') & h.latitude.notna() & h.longitude.notna()].copy(); hg=gpd.GeoDataFrame(hp,geometry=gpd.points_from_xy(hp.longitude,hp.latitude),crs=4326).to_crs(26912)
tree=cKDTree(np.c_[hg.geometry.x,hg.geometry.y]); centers=pr.geometry.centroid
D,ix=tree.query(np.c_[centers.x,centers.y]); p['hospital_km']=D/1000
print('hospital dist q',p.hospital_km.describe(percentiles=[.25,.5,.75,.9]).to_dict())
# subset high rank threshold vs 30 km; adjacency via projected geom; helper
q75=p.poverty_rate.quantile(.75); print('q75',q75,'selection',((p.poverty_rate>=q75)&(p.hospital_km>30)).sum())
# components queen/rook selected
from collections import deque
def comps(mask, rook=False):
 ids=list(p.index[mask]); adj={i:[] for i in ids}
 for pos,i in enumerate(ids):
  geom=pr.loc[i].geometry
  for j in ids[pos+1:]:
   other=pr.loc[j].geometry
   if geom.touches(other):
    inter=geom.boundary.intersection(other.boundary).length
    if not rook or inter>1: adj[i].append(j); adj[j].append(i)
 out=[]; seen=set()
 for i in ids:
  if i not in seen:
   stack=[i];seen.add(i); cc=[]
   while stack:
    x=stack.pop();cc.append(x)
    for y in adj[x]:
     if y not in seen:seen.add(y);stack.append(y)
   out.append(cc)
 return out
mask=(p.poverty_rate>=q75)&(p.hospital_km>30)
for r in [False,True]:
 cc=comps(mask,r); print('rook',r,'n comps',len(cc),'sizes',sorted([len(x) for x in cc],reverse=True))
 for c in sorted(cc,key=len,reverse=True):
  if len(c)>1 or True:
   z=p.loc[c]; print(len(c), 'tracts',z.NAME.tolist(), 'pop',z.total_population_est.sum(),'poverty',z.below_poverty_est.sum(),'distminmax',z.hospital_km.min(),z.hospital_km.max(),'rate',z.poverty_rate.mean())
