import os,pathlib, geopandas as gpd,pandas as pd
from shapely.geometry import Point
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',where="county_geoid = '42027'")
h=pd.read_csv(root/'hospitals.csv'); h=h[(h.state=='PA')&(h.county=='Centre')&(h.status=='OPEN')].copy()
pts=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs(32618)
rp=r.to_crs(32618)
for i,p in pts.iterrows():
 b=p.geometry.buffer(1000)
 sub=rp[rp.intersects(b)].copy()
 dup=sub[sub.geometry.to_wkb().duplicated(keep=False)]
 print('\n',p.hospital_id,p.type,'nearby feats',len(sub),'dups',len(dup))
 print(dup[['LINEARID','FULLNAME','RTTYP','MTFCC']].head(15).to_string(index=False))
 print('facility separations', [round(p.geometry.distance(q.geometry),1) for _,q in pts.iterrows() if q.hospital_id!=p.hospital_id])
