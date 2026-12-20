import os, geopandas as gpd, numpy as np, pandas as pd
from shapely.geometry import MultiPoint
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(D,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(D,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
hull=MultiPoint(list(a.geometry)).convex_hull
inside=m.geometry.apply(hull.covers).to_numpy(); bbox=(m.longitude.between(a.geometry.x.min(),a.geometry.x.max()) & m.latitude.between(a.geometry.y.min(),a.geometry.y.max())).to_numpy()
print('monitor within convex hull',inside.sum(),'bbox',bbox.sum(),'outside hull ids',m.loc[~inside,'site_id'].tolist())
# nearest point distances
P=np.deg2rad(np.array([(p.x,p.y) for p in a.geometry])); M=np.deg2rad(np.array([(p.x,p.y) for p in m.geometry]));
dlat=M[:,None,0]-P[None,:,0];dlon=M[:,None,1]-P[None,:,1]; h=np.sin(dlat/2)**2+np.cos(M[:,None,0])*np.cos(P[None,:,0])*np.sin(dlon/2)**2; ds=6371*2*np.arcsin(np.sqrt(h)); ix=ds.argmin(1);dist=ds[np.arange(len(m)),ix]
delta=b.predicted_ug_m3.to_numpy()[ix]-a.predicted_ug_m3.to_numpy()[ix]; obs=m.pm25_ug_m3.to_numpy();
for label,s in [('inside hull',inside),('outside hull',~inside),('inside bbox',bbox)]:
 for c,p in [('a',a.predicted_ug_m3.to_numpy()[ix]),('b',b.predicted_ug_m3.to_numpy()[ix])]:
  e=p[s]-obs[s]; print(label,c,int(s.sum()),'dist median/max',np.median(dist[s]) if s.any() else None,np.max(dist[s]) if s.any() else None,'bias/MAE/RMSE',np.mean(e) if s.any() else None,np.mean(abs(e)) if s.any() else None,np.sqrt(np.mean(e**2)) if s.any() else None)
print('inside changed n',sum(delta[inside]!=0),'mean discrepancy',np.mean(delta[inside]))
