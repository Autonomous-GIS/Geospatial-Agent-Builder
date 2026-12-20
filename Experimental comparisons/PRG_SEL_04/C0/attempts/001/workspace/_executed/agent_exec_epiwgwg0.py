import json,os,collections,rasterio,numpy as np
from pathlib import Path
j=json.load(open(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
print('crs geojson',j.get('crs'))
fs=[f for f in j['features'] if f['properties'].get('NAME','').lower()=='centre' and f['properties'].get('STATEFP')=='42']
print('matches',len(fs)); print(fs[0]['properties'] if fs else None, fs[0]['geometry']['type'] if fs else None)
with rasterio.open(Path(os.environ['AGENT_DATA_DIR'])/'landcover_pa.tif') as d:
 print('tags',d.tags(),d.tags(1)); print('colormap',d.colormap(1) if d.count==1 else '')
 if fs:
  from rasterio.mask import mask
  a,tr=mask(d,[fs[0]['geometry']],crop=True,all_touched=False)
  vals,c=np.unique(a[0][a[0]!=d.nodata],return_counts=True)
  print('crop',a.shape,'classes',list(zip(vals.tolist(),c.tolist())),'included',sum(c),'outside',np.count_nonzero(a[0]==d.nodata))