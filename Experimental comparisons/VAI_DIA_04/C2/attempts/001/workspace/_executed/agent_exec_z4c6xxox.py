import os,geopandas as gpd,json,numpy as np
from pathlib import Path
from shapely.geometry import shape
from shapely import intersection
from pyproj import Geod
root=Path(os.environ['AGENT_DATA_DIR']);db=root/'roads_pa.gpkg';j=json.loads((root/'counties.geojson').read_text());f=next(x for x in j['features'] if x['properties'].get('GEOID')=='42027')
b=gpd.GeoDataFrame([f['properties']],geometry=[shape(f['geometry'])],crs='OGC:CRS84')
a=gpd.read_file(db,layer='roads',where="county_geoid = '42027'",engine='pyogrio')
box=gpd.read_file(db,layer='roads',bbox=tuple(b.to_crs(4326).total_bounds),engine='pyogrio')
fac=1200/3937
am=a.to_crs(2271); bm=box.to_crs(2271); poly=b.to_crs(2271).geometry.iloc[0]
ci=intersection(bm.geometry.array,poly); lens=np.array([x.length*fac for x in ci]); whole=am.geometry.length.to_numpy()*fac
print('attribute',whole.sum()/1000,'clip',lens.sum()/1000,'diff',(lens.sum()-whole.sum())/1000,'pct',(lens.sum()/whole.sum()-1)*100)
box['clip_km']=lens; box['full_km']=bm.geometry.length.to_numpy()*fac
for tag in ['42027']:
 sub=box[box.county_geoid==tag];print('tagged',sub.clip_km.sum(),sub.full_km.sum(),(sub.full_km-sub.clip_km).sum(),(sub.clip_km>0.000001).sum(),len(sub))
sub=box[box.county_geoid!='42027'];print('other clip',sub.clip_km.sum(),sum(sub.clip_km>0.000001),len(sub))
