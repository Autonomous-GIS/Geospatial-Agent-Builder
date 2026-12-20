import geopandas as gpd,pandas as pd,pathlib,os,numpy as np
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(D/'hospitals.csv'); c=gpd.read_file(D/'counties.geojson'); p=c[c.GEOID.astype(str).str.zfill(5)=='04019'].to_crs('EPSG:32612'); geom=p.geometry.iloc[0]
opened=h[h.status.str.strip().str.upper()=='OPEN'].copy(); pts=gpd.GeoDataFrame(opened,geometry=gpd.points_from_xy(opened.longitude,opened.latitude),crs=4326).to_crs(32612)
d=pts.geometry.distance(geom); outside=d>1e-6
print('open points geographically outside county',int(outside.sum()),'within 5km',int((outside&(d<=5000)).sum()),'within 10km',int((outside&(d<=10000)).sum()))
print(pts.loc[outside&(d<=10000),['hospital_id','county','name']].assign(distance_km=d[outside&(d<=10000)]/1000).to_string(index=False))
for r in (5000,10000):
 for label,mask in [('all',d<=r),('inside',~outside & (d<=r))]:
  u=pts.loc[mask].geometry.buffer(r,quad_segs=32).union_all()
  print(r,label, u.intersection(geom).area/1e6, 'n',int(mask.sum()))