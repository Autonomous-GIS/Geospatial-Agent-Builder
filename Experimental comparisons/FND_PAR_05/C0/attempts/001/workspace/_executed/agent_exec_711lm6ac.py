import json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p))
for ft in d['features']:
 pr=ft['properties']
 if pr['NAME'].lower()=='king' and pr['STATEFP']=='53':
  print(pr,ft['geometry']['type'],len(ft['geometry']['coordinates'][0])); print(ft['geometry']['coordinates'][0][:3])
import rasterio,numpy as np
for fn in ['landcover_wa.tif','elevation_wa.tif']:
 with rasterio.open(os.path.join(os.environ['AGENT_DATA_DIR'],fn)) as ds:
  a=ds.read(1, out_shape=(min(1000,ds.height),min(1000,ds.width)))
  print(fn,'sample unique',np.unique(a,return_counts=True) if len(np.unique(a))<40 else (np.nanmin(a),np.nanmax(a),len(np.unique(a))))