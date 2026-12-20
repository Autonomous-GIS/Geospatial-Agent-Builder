import os,pathlib,geopandas as gpd,pandas as pd,math
from shapely.geometry import Point
root=pathlib.Path(os.environ['AGENT_DATA_DIR']);h=pd.read_csv(root/'hospitals.csv');h=h[(h.state=='PA')&(h.county=='Centre')&(h.status=='OPEN')]
roads=gpd.read_file(root/'roads_pa.gpkg',layer='roads',bbox=(h.longitude.min()-.03,h.latitude.min()-.03,h.longitude.max()+.03,h.latitude.max()+.03)).to_crs(32618)
allowed={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1780'}; roads=roads[roads.MTFCC.isin(allowed)]
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(32618)
rows=[]
for _,p in hg.iterrows():
 for rad in (500,1000):
  circle=p.geometry.buffer(rad,quad_segs=256)
  cand=roads.iloc[roads.sindex.query(circle,predicate='intersects')]
  vals=[]; seen=set()
  for _,r in cand.iterrows():
   inter=r.geometry.intersection(circle); l=inter.length
   if l<=0: continue
   vals.append(l)
   seen.add(r.geometry.wkb)
  dedup=0
  for key in seen:
   geom=roads.loc[roads.geometry.to_wkb()==key].geometry.iloc[0]
   dedup+=geom.intersection(circle).length
  rows.append({'id':p.hospital_id,'rad':rad,'raw':sum(vals),'dedup':dedup})
df=pd.DataFrame(rows)
for col in ['raw','dedup']:
 df[col+'_dens']=df[col]/1000/(math.pi*(df.rad/1000)**2)
 df['rank_'+col]=df.groupby('rad')[col+'_dens'].rank(method='min',ascending=False)
print(df.to_string(index=False))