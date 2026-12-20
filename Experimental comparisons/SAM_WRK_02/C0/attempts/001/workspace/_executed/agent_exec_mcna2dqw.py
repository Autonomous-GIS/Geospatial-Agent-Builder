import rasterio, os, json, numpy as np
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['elevation_wa.tif','landcover_wa.tif']:
 with rasterio.open(root/fn) as ds:
  print('\n',fn,'tags',ds.tags())
  print('band tags',ds.tags(1))
  a=ds.read(1, masked=True)
  print('valid minmax',a.min(),a.max())
  vals,c=np.unique(a.compressed(),return_counts=True)
  print('unique', list(zip(vals[:100].tolist(),c[:100].tolist())))
with open(root/'counties.geojson') as f: d=json.load(f)
for ft in d['features']:
 p=ft['properties']
 if p['NAME'].lower()=='king' and p['STATEFP']=='53': print('KING',p,ft['geometry']['type'],len(ft['geometry']['coordinates']))