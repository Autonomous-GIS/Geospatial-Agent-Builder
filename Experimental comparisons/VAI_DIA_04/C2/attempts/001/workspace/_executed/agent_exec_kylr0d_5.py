import os, geopandas as gpd, json, numpy as np, pandas as pd
from pathlib import Path
from shapely.geometry import shape
from shapely import intersection
from pyproj import Geod
root=Path(os.environ['AGENT_DATA_DIR']); gp=root/'roads_pa.gpkg'; js=json.loads((root/'counties.geojson').read_text())
f=next(f for f in js['features'] if f['properties'].get('GEOID')=='42027')
bnd=gpd.GeoDataFrame([f['properties']],geometry=[shape(f['geometry'])],crs='OGC:CRS84')
a=gpd.read_file(gp,layer='roads',where="county_geoid = '42027'",engine='pyogrio')
allbox=gpd.read_file(gp,layer='roads',bbox=tuple(bnd.total_bounds),engine='pyogrio')
geod=Geod(ellps='WGS84'); gl=lambda g: geod.geometry_length(g) if not g.is_empty else 0
allbox['full_geo']=np.array([gl(g) for g in allbox.geometry])
all_m=allbox.to_crs(26918); b_m=bnd.to_crs(26918).geometry.iloc[0]
clips=intersection(all_m.geometry.array,b_m)
clip_gdf=gpd.GeoDataFrame(geometry=list(clips),crs=26918).to_crs(4326)
allbox['clip_geo']=np.array([gl(g) for g in clip_gdf.geometry])
allbox['outside_geo']=allbox.full_geo-allbox.clip_geo
for name,sub in [('tagged Centre',allbox[allbox.county_geoid=='42027']),('tagged other',allbox[allbox.county_geoid!='42027'])]:
 print(name,'n',len(sub),'full km',sub.full_geo.sum()/1e3,'clip km',sub.clip_geo.sum()/1e3,'outside km',sub.outside_geo.sum()/1e3,'in-boundary records',sum(sub.clip_geo>.001))
print('center boundary only total',allbox.clip_geo.sum()/1e3,'full tag',allbox[allbox.county_geoid=='42027'].full_geo.sum()/1e3)
print('per geoid in boundary:')
print(allbox.groupby('county_geoid').agg(n=('full_geo','size'),intersect=('clip_geo',lambda x:sum(x>.001)),clip_km=('clip_geo',lambda x:x.sum()/1e3),full_km=('full_geo',lambda x:x.sum()/1e3)).sort_values('clip_km',ascending=False).head(15).to_string())
# Specific mismatch counts for center-tag records wholly outside / partly
sub=allbox[allbox.county_geoid=='42027']
print('center full > clip: all',len(sub),'zero clip',sum(sub.clip_geo<.001),'short by >0.1km',sum(sub.outside_geo>100),'outside km overall',sub.outside_geo.sum()/1e3,'largest outside km',sorted(sub.outside_geo/1e3,reverse=True)[:10])
print('other geoid in county >0.001 count',sum(allbox.loc[allbox.county_geoid!='42027','clip_geo']>.001))
