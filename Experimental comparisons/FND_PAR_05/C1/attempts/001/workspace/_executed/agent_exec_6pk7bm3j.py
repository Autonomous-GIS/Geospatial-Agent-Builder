import os,json,collections
from pathlib import Path
import rasterio, numpy as np
D=Path(os.environ['AGENT_DATA_DIR'])
x=json.load(open(D/'counties.geojson'))
for f in x['features']:
 p=f['properties']
 if p.get('GEOID')=='53033' or p.get('NAME')=='King' and p.get('STATEFP')=='53': print(p, f['geometry']['type'])
with rasterio.open(D/'landcover_wa.tif') as ds:
 a=ds.read(1)
 u,c=np.unique(a,return_counts=True); print(list(zip(u.tolist(),c.tolist())))
