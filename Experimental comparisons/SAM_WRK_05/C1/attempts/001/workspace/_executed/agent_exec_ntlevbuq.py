import geopandas as gpd,pandas as pd,numpy as np, pathlib, os
from shapely.geometry import Point
from scipy.spatial import cKDTree
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(D/'tracts_az.gpkg'); ac=pd.read_csv(D/'acs_az.csv'); h=pd.read_csv(D/'hospitals.csv')
p=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='021')].copy(); p['GEOID']=p.GEOID.astype(str)
a=ac[(ac.state==4)&(ac.county==21)].copy(); a['GEOID']=a.GEOID.astype('int64').astype(str).str.zfill(11)
p=p.merge(a[['GEOID','total_population_est','poverty_universe_est','below_poverty_est']],on='GEOID',validate='1:1')
p['poverty_rate']=p.below_poverty_est/p.poverty_universe_est.replace(0,np.nan)
# nearest AZ open hospital from projected representative points
hp=h[(h.state=='AZ')&(h.status=='OPEN')&h.latitude.notna()&h.longitude.notna()].copy()
hg=gpd.GeoDataFrame(hp,geometry=gpd.points_from_xy(hp.longitude,hp.latitude),crs='EPSG:4326').to_crs('EPSG:26912')
pp=p.to_crs('EPSG:26912'); rp=pp.geometry.representative_point(); tree=cKDTree(np.c_[hg.geometry.x,hg.geometry.y]); d,ix=tree.query(np.c_[rp.x,rp.y]); p['nearest_open_km']=d/1000
for v in ['poverty_rate','nearest_open_km']:
 print(v,'quantiles',p[v].quantile([.5,.7,.75,.8,.9]).round(4).to_dict(),'null',p[v].isna().sum())
# adjacency candidate pairs
geoms=list(pp.geometry); pairs=[]
for i,gi in enumerate(geoms):
 for j in range(i+1,len(geoms)):
  if gi.touches(geoms[j]):
   inter=gi.boundary.intersection(geoms[j].boundary)
   pairs.append((i,j,inter.length))
print('adj pairs',len(pairs),'rook > 1m',sum(x[2]>1 for x in pairs),'corner only',sum(x[2]<=1 for x in pairs))
import networkx as nx
for q in [.7,.75,.8]:
 a1=p.poverty_rate>=p.poverty_rate.quantile(q); a2=p.nearest_open_km>=p.nearest_open_km.quantile(q); sel=a1&a2
 for rule in ['rook','queen']:
  G=nx.Graph(); G.add_nodes_from(np.where(sel)[0])
  for i,j,l in pairs:
   if sel.iloc[i] and sel.iloc[j] and (rule=='queen' or l>1):G.add_edge(i,j)
  cs=sorted([sorted(c) for c in nx.connected_components(G)],key=lambda c:(-len(c),c[0]))
  print(q,rule,'cutoffs',round(p.poverty_rate.quantile(q),3),round(p.nearest_open_km.quantile(q),2),'selected',sel.sum(),'comps',[(len(c),int(p.iloc[c].total_population_est.sum()),[p.iloc[k].GEOID for k in c]) for c in cs])
print('geo bounds projected',pp.total_bounds,'county total pop',p.total_population_est.sum())