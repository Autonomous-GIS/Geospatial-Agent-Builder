import json, os, numpy as np, rasterio, geopandas as gpd
from shapely.geometry import shape
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
d=json.load(open(base/'counties.geojson'))
f=next(f for f in d['features'] if f['properties'].get('NAME')=='King' and f['properties'].get('STATEFP')=='53')
print('geom',f['geometry']['type'],f['properties'])
with rasterio.open(base/'landcover_wa.tif') as ds:
 a=ds.read(1)
 vals,cts=np.unique(a,return_counts=True)
 print('all values',list(zip(vals.tolist(),cts.tolist())))
 print('mask full available')
