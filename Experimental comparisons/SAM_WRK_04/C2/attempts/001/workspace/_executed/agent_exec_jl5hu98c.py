import os, fiona, geopandas as gpd, rasterio, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
c=gpd.read_file(D/'counties.geojson'); county=c[c.GEOID=='42027']; print(county[['GEOID','NAME']].to_string(index=False),county.total_bounds)
with fiona.open(D/'roads_pa.gpkg') as s:
 from collections import Counter
 print('road schema',s.schema)
 counts=Counter()
 sample=[]
 for f in s:
  p=f['properties']
  if p.get('county_geoid')=='42027': counts[(p.get('MTFCC'),p.get('RTTYP'))]+=1
 print('county codes',counts.most_common(30))
with rasterio.open(D/'landcover_pa.tif') as r:
 from rasterio.mask import mask
 geom=county.to_crs(r.crs).geometry
 arr,trans=mask(r,[geom.iloc[0]],crop=True,filled=False)
 x=arr[0].compressed(); print('county class values/freq', dict(zip(*np.unique(x,return_counts=True))))
 print('mask shape',arr.shape,'pixels',len(x))
