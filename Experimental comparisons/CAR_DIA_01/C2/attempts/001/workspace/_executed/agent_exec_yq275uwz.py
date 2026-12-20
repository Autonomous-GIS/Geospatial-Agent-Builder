# Compute candidate label anchors away from points where feasible
import os, pathlib, pandas as pd, geopandas as gpd, numpy as np
from scipy.spatial import cKDTree
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); raw=pd.read_csv(root/'hospitals.csv'); c=gpd.read_file(root/'counties.geojson')
metro=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
sel=raw[(raw.state=='TX')&raw.county.isin(metro)]
p=gpd.GeoDataFrame(sel,geometry=gpd.points_from_xy(sel.longitude,sel.latitude),crs=4326).to_crs(32614)
pol=c[(c.STATEFP.astype(str).str.zfill(2)=='48')&c.NAME.isin(metro)].to_crs(32614)
for _,r in pol.iterrows():
 geom=r.geometry; sub=p[p.county.eq(r.NAME)] # attr matches though 3 mismatches minor
 rp=geom.representative_point(); tree=cKDTree(np.array([(q.x,q.y) for q in p.geometry]))
 cur=tree.query([[rp.x,rp.y]])[0][0]/1000
 minx,miny,maxx,maxy=geom.bounds
 xs=np.arange(minx,maxx+1,4000); ys=np.arange(miny,maxy+1,4000)
 cand=[]
 for x in xs:
  for y in ys:
   pt=__import__('shapely').geometry.Point(x,y)
   if geom.contains(pt) and geom.boundary.distance(pt)>12000:
    d=tree.query([[x,y]])[0][0]/1000
    cand.append((d,x,y))
 best=max(cand,default=(0,0,0))
 print(r.NAME, 'current',round(cur,1),'best',round(best[0],1), 'xy',round(best[1]),round(best[2]))
