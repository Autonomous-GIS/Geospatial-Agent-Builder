import geopandas as gpd,pandas as pd,numpy as np, os
from pathlib import Path
from scipy.spatial import cKDTree
b=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(b/'tracts_az.gpkg'); a=pd.read_csv(b/'acs_az.csv',dtype={'GEOID':str}); h=pd.read_csv(b/'hospitals.csv')
p=g[g.COUNTYFP.eq('021')].copy().merge(a,on='GEOID',how='left',validate='one_to_one',suffixes=('_shape','_acs'))
p['poverty_rate']=p.below_poverty_est/p.poverty_universe_est
pr=p.to_crs(26912); hp=h[h.status.str.upper().eq('OPEN') & h.latitude.notna() & h.longitude.notna()]; hg=gpd.GeoDataFrame(hp,geometry=gpd.points_from_xy(hp.longitude,hp.latitude),crs=4326).to_crs(26912)
tree=cKDTree(np.c_[hg.geometry.x,hg.geometry.y]); centers=pr.geometry.centroid; D,ix=tree.query(np.c_[centers.x,centers.y]); p['hospital_km']=D/1000
from collections import deque
def comps(mask, rook=False):
 ids=list(p.index[mask]); adj={i:[] for i in ids}
 for pos,i in enumerate(ids):
  for j in ids[pos+1:]:
   x=pr.loc[i].geometry; y=pr.loc[j].geometry
   if x.touches(y):
    length=x.boundary.intersection(y.boundary).length
    if not rook or length>1: adj[i].append(j);adj[j].append(i)
 out=[];seen=set()
 for i in ids:
  if i not in seen:
   st=[i];seen.add(i);cc=[]
   while st:
    x=st.pop();cc.append(x)
    for y in adj[x]:
     if y not in seen:seen.add(y);st.append(y)
   out.append(cc)
 return out
q75=p.poverty_rate.quantile(.75)
for pct in [.667,.75,.8]:
 q=p.poverty_rate.quantile(pct)
 for dist in [20,30,40]:
  m=(p.poverty_rate>=q)&(p.hospital_km>dist)
  for rook in [False,True]:
   cc=comps(m,rook)
   print(f'p{pct} d>{dist} {"rook" if rook else "queen"}: screened {m.sum()}, comps {len(cc)}, sizes {sorted([len(c) for c in cc],reverse=True)}')
m=(p.poverty_rate>=q75)&(p.hospital_km>30)
print('primary selected details')
for n,c in enumerate(sorted(comps(m),key=lambda c:(-len(c),str(p.loc[c[0],'GEOID']))),1):
 z=p.loc[c]
 print(n,len(c),list(zip(z.GEOID,z.NAME_shape,z.poverty_rate.round(3),z.hospital_km.round(1),z.INTPTLAT,z.INTPTLON)), 'pop',z.total_population_est.sum(),'below',z.below_poverty_est.sum(),'avg rate',z.below_poverty_est.sum()/z.poverty_universe_est.sum())
