import os, geopandas as gpd, json, numpy as np, pandas as pd
from pathlib import Path
from shapely.geometry import shape
from shapely import intersection
from pyproj import Geod
root=Path(os.environ['AGENT_DATA_DIR']); gp=root/'roads_pa.gpkg'; js=json.loads((root/'counties.geojson').read_text())
f=next(f for f in js['features'] if f['properties'].get('GEOID')=='42027')
bnd=gpd.GeoDataFrame([f['properties']],geometry=[shape(f['geometry'])],crs='OGC:CRS84').to_crs('EPSG:4326')
a=gpd.read_file(gp,layer='roads',where="county_geoid = '42027'",engine='pyogrio')
allbox=gpd.read_file(gp,layer='roads',bbox=tuple(bnd.total_bounds),engine='pyogrio')
# validate basics
print('bbox total',len(allbox),'types',allbox.geom_type.value_counts().to_dict(),'missing',allbox.geometry.isna().sum(),'empty',allbox.geometry.is_empty.sum(),'invalid',(~allbox.geometry.is_valid).sum())
print('attribute nulls',a[['county_geoid','state_code','LINEARID','MTFCC']].isna().sum().to_dict())
# geographic geodesic, source CRS WGS84 ellipsoid
geod=Geod(ellps='WGS84')
def gl(g): return geod.geometry_length(g) if g is not None and not g.is_empty else 0.
a_geo=np.array([gl(g) for g in a.geometry])
# UTM projected estimate and clip
utm='EPSG:26918'
a_m=a.to_crs(utm); a_proj=a_m.geometry.length.to_numpy()
all_m=allbox.to_crs(utm); b_m=bnd.to_crs(utm).geometry.iloc[0]
clips=intersection(all_m.geometry.array,b_m)
cliplens=np.array([g.length for g in clips])
# per-record geodesic lengths of clipped forms via transform back
clippedgdf=gpd.GeoDataFrame(geometry=list(clips),crs=utm).to_crs('EPSG:4326')
clip_geo=np.array([gl(g) for g in clippedgdf.geometry])
inside=clip_geo > 0.001
print('attr geod km',a_geo.sum()/1000,'attr UTM km',a_proj.sum()/1000,'attr records',len(a),'zero',sum(a_geo==0))
print('spatial fragments UTM km',cliplens.sum()/1000,'spatial fragments geod km',clip_geo.sum()/1000,'active record fragments',inside.sum(),'all bbox',len(allbox))
print('delta spatial-attr geod km',(clip_geo.sum()-a_geo.sum())/1000,'pct',(clip_geo.sum()/a_geo.sum()-1)*100)
print('delta proj attr/spatial',(cliplens.sum()-a_proj.sum())/1000)
# geom tag in bbox and within area totals by owner
allbox['clip_m']=cliplens; allbox['clip_geod']=clip_geo
print('inside clip by county',allbox.groupby('county_geoid').agg(n=('fid','count'),n_clip=('clip_geod',lambda x:(x>.001).sum()),clip_km=('clip_geod',lambda x:x.sum()/1000)).sort_values('clip_km',ascending=False).head(15).to_string())
# tagged attr full outside? length remaining vs clipped
atr=allbox[allbox.county_geoid=='42027']
print('tag subset bbox length geod',sum(gl(g) for g in atr.geometry)/1000,'clipped tagged',atr.clip_geod.sum()/1000,'outside difference km',(sum(gl(g) for g in atr.geometry)-atr.clip_geod.sum())/1000,'records clipped fraction', (atr.clip_geod>.001).sum(), '/',len(atr))
# county assignment roads in poly not assigned
print('roads geometry intersect but not tagged Centre sum',allbox[allbox.county_geoid!='42027'].clip_geod.sum()/1000)
