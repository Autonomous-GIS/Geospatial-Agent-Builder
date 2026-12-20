import geopandas as gpd,pandas as pd,numpy as np,os
from scipy.spatial import cKDTree
D=os.environ['AGENT_DATA_DIR']; p=gpd.read_file(D+'/tracts_az.gpkg'); a=pd.read_csv(D+'/acs_az.csv'); h=pd.read_csv(D+'/hospitals.csv'); p=p[p.COUNTYFP=='021'].copy(); a.GEOID=a.GEOID.astype(str).str.zfill(11); p.GEOID=p.GEOID.astype(str); p=p.merge(a,on='GEOID').to_crs(32612); hh=h[(h.state=='AZ')&(h.status=='OPEN')]; hp=gpd.GeoDataFrame(hh,geometry=gpd.points_from_xy(hh.longitude,hh.latitude),crs=4326).to_crs(32612); cp=p.geometry.centroid; p['near']=cKDTree(np.c_[hp.geometry.x,hp.geometry.y]).query(np.c_[cp.x,cp.y])[0]/1000; p['rate']=p.below_poverty_est/p.poverty_universe_est
s=p.sindex; adj={i:set() for i in p.index}
for i,geom in p.geometry.items():
 for j in s.query(geom):
  if j>i:
   shared=geom.boundary.intersection(p.geometry.loc[j].boundary).length
   if shared>1: adj[i].add(j);adj[j].add(i)
for thresholds in [(p.rate.quantile(.75),20),(p.rate.quantile(.6),20),(p.rate.quantile(.75),15),(p.rate.quantile(.75),25)]:
 rate,dis=thresholds; ids=set(p.index[(p.rate>=rate)&(p.near>=dis)]); cs=[]
 while ids:
  todo=[ids.pop()]; cc=[]
  while todo:
   i=todo.pop();cc.append(i); ns=adj[i]&ids;ids-=ns;todo+=list(ns)
  cs.append(cc)
 print('\n',rate,dis,[(len(c),int(p.loc[c,'total_population_est'].sum()),[p.loc[i,'GEOID'] for i in c]) for c in sorted(cs,key=len,reverse=True)])