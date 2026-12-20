import os, rasterio, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(p/'landcover_pa.tif') as s:
 print(s.profile)
 print('bounds',s.bounds,'crs',s.crs,'nodata',s.nodata)
 print('tags',s.tags())
 import numpy as np
 # window values histogram
 a=s.read(1)
 print('shape',a.shape,'values',np.unique(a,return_counts=True))
with open(p/'counties.geojson') as f: g=json.load(f)
print(g.keys(),len(g['features']))
print(g['features'][0].keys(),g['features'][0]['properties'])
