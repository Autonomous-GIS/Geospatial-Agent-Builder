import os, pathlib, geopandas as gpd, pandas as pd, shapely, numpy as np
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.STATEFP.eq('04')].copy(); c['GEOID']=c.GEOID.astype(str).str.zfill(5)
r=gpd.read_file(D/'roads_az.gpkg',engine='pyogrio')
# Test segment midpoints against county polygon with supplied county key, projected for consistent geometry ops
c=c.to_crs('EPSG:5070').set_index('GEOID')
r=r.to_crs('EPSG:5070')
mid=shapely.line_interpolate_point(r.geometry.array,0.5,normalized=True)
byid=c.geometry.to_dict()
assigned=np.array([byid[k] for k in r.county_geoid], dtype=object)
inside=shapely.covers(assigned,mid)
print('Midpoints within assigned polygons',int(inside.sum()),'of',len(r),'outside',int((~inside).sum()),'percent',100*(~inside).mean())
# outside diagnostic dimensions / class
if (~inside).any():
 print(r.loc[~inside,'MTFCC'].value_counts().head().to_dict())
