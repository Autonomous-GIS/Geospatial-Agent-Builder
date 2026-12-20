import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
from scipy.spatial import cKDTree
b=Path(os.environ['AGENT_DATA_DIR']);g=gpd.read_file(b/'tracts_az.gpkg');a=pd.read_csv(b/'acs_az.csv',dtype={'GEOID':str});h=pd.read_csv(b/'hospitals.csv')
p=g[g.COUNTYFP.eq('021')].copy().merge(a,on='GEOID',validate='one_to_one',suffixes=('_shape','_acs'));p['poverty_rate']=p.below_poverty_est/p.poverty_universe_est
pr=p.to_crs(26912); hp=h[(h.status.str.upper()=='OPEN')&(h.state=='AZ')&h.latitude.notna()&h.longitude.notna()]; hg=gpd.GeoDataFrame(hp,geometry=gpd.points_from_xy(hp.longitude,hp.latitude),crs=4326).to_crs(26912)
tree=cKDTree(np.c_[hg.geometry.x,hg.geometry.y]); c=pr.geometry.centroid; D,I=tree.query(np.c_[c.x,c.y]);p['d']=D/1000
print('AZ open facilities',len(hp),'dist q',p.d.describe(percentiles=[.5,.75,.9]).to_dict())
from collections import deque
def comps(mask,rook=False):
 ids=list(p.index[mask]);adj={i:[] for i in ids}
 for ii,i in enumerate(ids):
  x=pr.loc[i].geometry
  for j in ids[ii+1:]:
   y=pr.loc[j].geometry
   if x.touches(y) and (not rook or x.boundary.intersection(y.boundary).length>1):adj[i].append(j);adj[j].append(i)
 result=[];seen=set()
 for i in ids:
  if i not in seen:
   stack=[i];seen.add(i);cc=[]
   while stack:
    k=stack.pop();cc.append(k)
    for t in adj[k]:
     if t not in seen:seen.add(t);stack.append(t)
   result.append(cc)
 return result
for pct in [.667,.75,.8]:
 q=p.poverty_rate.quantile(pct)
 for d in [20,30,40]:
  m=(p.poverty_rate>=q)&(p.d>d)
  for r in [False,True]:
   cs=comps(m,r); print(pct,d,r,m.sum(),len(cs),sorted(map(len,cs),reverse=True))
q=p.poverty_rate.quantile(.75);m=(p.poverty_rate>=q)&(p.d>30)
for i,cc in enumerate(sorted(comps(m),key=lambda x:(-len(x),str(p.loc[x[0],'GEOID']))),1):
 z=p.loc[cc]; print('cluster',i,'geos',z.GEOID.tolist(),'tract',z.NAME_shape.tolist(),'pop',z.total_population_est.sum(),'poor',z.below_poverty_est.sum(),'rate',z.below_poverty_est.sum()/z.poverty_universe_est.sum(),'dist',z.d.tolist())
