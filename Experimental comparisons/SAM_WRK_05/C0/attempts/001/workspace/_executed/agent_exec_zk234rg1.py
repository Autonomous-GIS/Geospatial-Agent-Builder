# replicate base selected and print location/name/numeric stats, sensitivities detailed
import geopandas as gpd,pandas as pd,numpy as np,os
from scipy.spatial import cKDTree
D=os.environ['AGENT_DATA_DIR']; p=gpd.read_file(D+'/tracts_az.gpkg'); a=pd.read_csv(D+'/acs_az.csv'); h=pd.read_csv(D+'/hospitals.csv'); p=p[p.COUNTYFP=='021'].copy(); a['GEOID']=a.GEOID.astype(str).str.zfill(11); p['GEOID']=p.GEOID.astype(str); p=p.merge(a,on='GEOID'); p=p.to_crs(32612); hg=gpd.GeoDataFrame(h[(h.state=='AZ')&(h.status=='OPEN')],geometry=gpd.points_from_xy(h[(h.state=='AZ')&(h.status=='OPEN')].longitude,h[(h.state=='AZ')&(h.state=='AZ')&(h.status=='OPEN')].latitude),crs=4326).to_crs(32612)
# correction possible same mask
cen=p.geometry.centroid; pts=np.array([(x,y) for x,y in zip(cen.x,cen.y)]); p['near_km']=cKDTree(np.array([(z.x,z.y) for z in hg.geometry])).query(pts)[0]/1000;p['rate']=p.below_poverty_est/p.poverty_universe_est
p4326=p.to_crs(4326); p['lat']=p4326.geometry.centroid.y; p['lon']=p4326.geometry.centroid.x
s=p.sindex; adj={i:set() for i in p.index}
for i,geom in p.geometry.items():
 for j in s.query(geom,predicate='touches'):
  if i!=j:adj[i].add(j)
mask=(p.rate>=p.rate.quantile(.75))&(p.near_km>=20); ids=set(p.index[mask]); ccs=[]
while ids:
 todo=[ids.pop()]; cc=[]
 while todo:
  i=todo.pop();cc.append(i); more=adj[i]&ids; ids-=more;todo+=list(more)
 ccs.append(cc)
ccs=sorted(ccs,key=len,reverse=True)
for k,cc in enumerate(ccs,1):
 d=p.loc[cc]; print('\nCLUSTER',k,'tracts',len(d),'pop',d.total_population_est.sum(),'poverty',d.below_poverty_est.sum(),'weighted',d.below_poverty_est.sum()/d.poverty_universe_est.sum(),'dist range/mean',d.near_km.min(),d.near_km.mean(),d.near_km.max(),'centroid',d.lat.mean(),d.lon.mean())
 print(d[['GEOID','NAMELSAD','total_population_est','below_poverty_est','rate','near_km','lat','lon']].sort_values('GEOID').to_string(index=False))
