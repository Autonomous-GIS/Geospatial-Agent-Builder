import json, pathlib, os
from shapely.geometry import shape
import rasterio
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); gj=json.load(open(root/'counties.geojson'))
f=next(x for x in gj['features'] if x['properties'].get('NAME')=='Pima' and x['properties'].get('STATEFP')=='04')
g=shape(f['geometry']); print(f['properties']); print('bbox',g.bounds, 'area deg2',g.area)
with rasterio.open(root/'elevation_az.tif') as s:
 w=rasterio.windows.from_bounds(*g.bounds, transform=s.transform).round_offsets().round_lengths()
 print('window',w)
 a=s.read(1,window=w,masked=True)
 import numpy as np
 v=a.compressed(); print('shape',a.shape,'valid',v.size,'fraction',v.size/a.size,'range',np.percentile(v,[0,1,10,25,50,75,90,99,100]))
print('lib',rasterio.__version__)
