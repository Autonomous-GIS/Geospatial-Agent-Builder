import os,json,rasterio,numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
d=json.load(open(w/'coconino_joint_coverage.json'))
with rasterio.open(w/'joint_coverage.tif') as ds:
 a=ds.read(1); vals,cnt=np.unique(a,return_counts=True)
 print(ds.crs,ds.res,ds.width,ds.height,ds.nodata,dict(zip(vals.tolist(),cnt.tolist())), 'json joint',d['coverage']['joint_valid_cells'],'tags',ds.tags())
assert ds.crs.to_epsg()==5070 and set(vals.tolist()) <= {0,1}
assert int(a.sum())==d['coverage']['joint_valid_cells']
assert d['coverage']['joint_valid_pct_of_county_grid_cells']>99.9
print('JSON and raster validated')