import os, pandas as pd, geopandas as gpd, shapely, math
from pyproj import CRS
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(base+'/hospitals.csv')
h=h[(h['state'].str.upper()=='TX') & (h['county'].str.upper()=='TRAVIS') & (h['status'].str.upper()=='OPEN')].copy()
h=h[h.latitude.notna() & h.longitude.notna()].copy()
# Local regional metric projection, meters
crs='EPSG:32614'
pts=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs(crs)
# 5 km radius plus ample geographic bbox margin for complete source retrieval
bbox=(h.longitude.min()-.08,h.latitude.min()-.08,h.longitude.max()+.08,h.latitude.max()+.08)
r=gpd.read_file(base+'/roads_tx.gpkg',layer='roads',bbox=bbox,engine='pyogrio')
# Include MTFCC road/vehicular-road categories; omit walkway and bike-path classes.
include={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
r=r[r.MTFCC.isin(include)].copy()
# Keep linework and deduplicate exact coincident line geometries (orientation-insensitive)
r=r[r.geometry.notna() & ~r.geometry.is_empty & r.geom_type.isin(['LineString','MultiLineString'])].copy()
r=r.to_crs(crs)
# normalize available in shapely 2; fallback exact WKB
try: keys=r.geometry.map(lambda g: shapely.normalize(g).wkb)
except Exception: keys=r.geometry.to_wkb()
pre=len(r); r=r.loc[~keys.duplicated()].copy(); post=len(r)
# Avoid sliver/non-line outputs; intersection of lines and circular buffers has linear geom components
sidx=r.sindex
rows=[]
for idx,row in pts.iterrows():
 rec={k:row[k] for k in ['hospital_id','name','state','county','county_fips','latitude','longitude','type','status']}
 for radius in (1000,5000):
  buf=row.geometry.buffer(radius, resolution=64)
  candidates=list(sidx.query(buf,predicate='intersects'))
  length=0.0
  for j in candidates:
   geom=r.geometry.iloc[j]
   inter=geom.intersection(buf)
   if not inter.is_empty: length+=inter.length
  area=buf.area
  tag=f'{radius//1000}km'
  rec[f'road_length_km_{tag}']=length/1000
  rec[f'buffer_area_km2_{tag}']=area/1e6
  rec[f'road_density_km_per_km2_{tag}']=(length/1000)/(area/1e6)
 rows.append(rec)
outdf=pd.DataFrame(rows).sort_values('hospital_id')
path=os.path.join(out,'hospital_road_context.csv'); outdf.to_csv(path,index=False,float_format='%.6f')
print('Hospitals',len(h),'road rows in bbox included pre/postdedup',pre,post,'selected MTFCC counts',r.MTFCC.value_counts().to_dict())
print('CSV',path,os.path.getsize(path)); print(outdf[['road_length_km_1km','road_length_km_5km','road_density_km_per_km2_1km','road_density_km_per_km2_5km']].describe().round(3).to_string())
print('sample',outdf.head(3).to_string(index=False))