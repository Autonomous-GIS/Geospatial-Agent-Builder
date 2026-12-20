import rasterio, numpy as np, os, json
from collections import Counter
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_fl.tif')
with rasterio.open(p) as r:
 a=r.read(1); vals,c=np.unique(a,return_counts=True); print(list(zip(vals.tolist(),c.tolist())))
d=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
for f in d['features']:
 if f['properties']['NAME'] in ['Miami-Dade','Broward','Palm Beach']:
  print(f['properties'],f['geometry']['type'])