import os,pathlib,geopandas as gpd,pandas as pd
from shapely.geometry import Point
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(root/'hospitals.csv'); h=h[(h.state=='PA')&(h.county=='Centre')&(h.status=='OPEN')]
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',bbox=(h.longitude.min()-.03,h.latitude.min()-.03,h.longitude.max()+.03,h.latitude.max()+.03)).to_crs(32618)
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(32618)
for (_,row) in hg.iterrows():
 cand=r[r.intersects(row.geometry.buffer(1000,quad_segs=256))]
 dup=cand[cand.geometry.to_wkb().duplicated(keep=False)].copy()
 if len(dup):
  print('hospital',row.hospital_id)
  for key,g in dup.groupby(dup.geometry.to_wkb()):
   if len(g)>1: print(g[['LINEARID','FULLNAME','RTTYP','MTFCC']].to_dict('records'),'length',g.geometry.iloc[0].length,'ids',g.LINEARID.tolist())
