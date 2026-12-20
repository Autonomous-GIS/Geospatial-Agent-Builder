import json, collections, rasterio, numpy as np, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
j=json.load(open(p)); print(j.keys(),len(j['features'])); print(j.get('crs'))
for feat in j['features']:
 props=feat['properties']
 if 'Travis' in str(props): print(props)
with rasterio.open(Path(os.environ['AGENT_DATA_DIR'])/'landcover_tx.tif') as ds:
 a=ds.read(1); u,c=np.unique(a,return_counts=True); print(list(zip(u.tolist(),c.tolist())))
