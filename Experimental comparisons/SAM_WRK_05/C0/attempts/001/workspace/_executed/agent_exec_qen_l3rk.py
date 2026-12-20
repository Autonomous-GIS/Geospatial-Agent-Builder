import geopandas as gpd,pandas as pd,numpy as np,os
from scipy.spatial import cKDTree
from shapely.geometry import Point
D=os.environ['AGENT_DATA_DIR']; p=gpd.read_file(D+'/tracts_az.gpkg'); a=pd.read_csv(D+'/acs_az.csv'); h=pd.read_csv(D+'/hospitals.csv')
p=p[p.COUNTYFP=='021'].copy(); a['GEOID']=a.GEOID.astype(str).str.zfill(11); p['GEOID']=p.GEOID.astype(str); p=p.merge(a,on='GEOID'); p=p.to_crs(32612); h=h[(h.state=='AZ')&(h.status.str.upper()=='OPEN')].copy(); print('AZ open',len(h),h.county.value_counts().to_dict())
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(32612)
cent=p.geometry.centroid
xy=np.array(list(zip(cent.x,cent.y))); hx=np.array(list(zip(hg.geometry.x,hg.geometry.y)))
p['near_km']=cKDTree(hx).query(xy)[0]/1000;p['rate']=p.below_poverty_est/p.poverty_universe_est
print('dist q',p.near_km.quantile([.5,.75,.8,.9,.95,1]).to_dict(),'poverty top',p.sort_values('rate',ascending=False)[['GEOID','NAMELSAD','rate','near_km']].head(15).to_string(index=False))
# adjacency graph by shared boundary, components for threshold poverty percentile among whole county and distances
s=p.sindex
adj={i:set() for i in p.index}
for i,geom in p.geometry.items():
 for j in s.query(geom,predicate='touches'):
  if i!=j: adj[i].add(j)
def comps(mask):
 ids=set(p.index[mask]); out=[]
 while ids:
  stack=[ids.pop()]; cc=[]
  while stack:
   x=stack.pop(); cc.append(x)
   ns=adj[x]&ids
   ids-=ns; stack.extend(ns)
  out.append(cc)
 return sorted(out,key=len,reverse=True)
for q in [.5,.6,.67,.75]:
 cutoff=p.rate.quantile(q)
 for dist in [15,20,25,30]:
  cc=comps((p.rate>=cutoff)&(p.near_km>=dist))
  print(q,round(cutoff,3),dist,[(len(c),round(p.loc[c,'total_population_est'].sum()),round(p.loc[c,'rate'].mean(),3),round(p.loc[c,'near_km'].mean(),1)) for c in cc if len(c)>=2])