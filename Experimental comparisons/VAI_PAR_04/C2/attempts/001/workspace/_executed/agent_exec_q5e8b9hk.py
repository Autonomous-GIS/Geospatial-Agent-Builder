import os, rasterio, numpy as np, fiona
from rasterio.mask import mask
from rasterio.warp import transform_geom
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
with fiona.open(D/'counties.geojson') as src:
 f=next(x for x in src if x['properties']['GEOID']=='04005')
 geom=transform_geom(src.crs, 'EPSG:5070', f['geometry'])
with rasterio.open(D/'landcover_az.tif') as ds:
 out, tr=mask(ds,[geom],crop=True,all_touched=False,filled=False)
 a=out[0]
 valid=~np.ma.getmaskarray(a)
 vals=a.data[valid]
 u,c=np.unique(vals,return_counts=True)
 print('shape',a.shape,'valid',valid.sum(),'values',list(zip(u.tolist(),c.tolist())))
 print('unique',len(u),'total masked',a.size,'mask count',np.ma.getmaskarray(a).sum())
