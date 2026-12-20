import os, geopandas as gpd, pandas as pd, numpy as np, rasterio, json, collections
from rasterio.features import rasterize
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
c=gpd.read_file(D+'/counties.geojson'); az=c[c.STATEFP=='04'].copy(); print('AZ counties',len(az),az[['GEOID','NAME','CENSUSAREA']].to_string(index=False))
r=gpd.read_file(D+'/roads_az.gpkg')
print('road state',r.state_code.value_counts().to_dict(),'county codes',r.county_geoid.nunique(),r.county_geoid.isna().sum())
print('MTFCC',r.MTFCC.value_counts().to_dict())
print('RTTYP',r.RTTYP.value_counts(dropna=False).to_dict())
print('AZ roads classes',r[r.state_code=='AZ'].MTFCC.value_counts().to_dict())
print('AZ geoid counts',r[r.state_code=='AZ'].county_geoid.value_counts().sort_index().to_dict())
with rasterio.open(D+'/landcover_az.tif') as ds:
 vals,cts=np.unique(ds.read(1),return_counts=True); print('raster values',dict(zip(vals.tolist(),cts.tolist())))
 print('crs bounds',ds.bounds)
# geometries, area project + centroid extents
print('invalid AZ',(~az.geometry.is_valid).sum(),'null',az.geometry.isna().sum())
azp=az.to_crs(5070); print('area km2', (azp.area/1e6).describe().to_dict()); print(azp[['NAME','GEOID']].assign(area_km2=azp.area/1e6).sort_values('NAME').to_string(index=False))
