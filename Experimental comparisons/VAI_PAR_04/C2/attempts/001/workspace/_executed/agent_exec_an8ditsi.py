import rasterio, fiona, numpy as np, os
from pathlib import Path
from rasterio.warp import transform_geom
from rasterio.mask import mask
from rasterio.features import geometry_mask
D=Path(os.environ['AGENT_DATA_DIR'])
with fiona.open(D/'counties.geojson') as src:
 f=next(x for x in src if x['properties'].get('GEOID')=='04005')
 geom=transform_geom(src.crs,'EPSG:5070',f['geometry'])
with rasterio.open(D/'landcover_az.tif') as ds:
 out,tr=mask(ds,[geom],crop=True,all_touched=False,filled=False)
 inside=geometry_mask([geom],out.shape[1:],tr,invert=True,all_touched=False)
 valid=~np.ma.getmaskarray(out[0])
 print('pixel-center selected within cropped grid',int(inside.sum()),'valid selected',int((inside&valid).sum()),'selected nodata',int((inside&~valid).sum()))
 print('all_touched sensitivity')
 out2,_=mask(ds,[geom],crop=True,all_touched=True,filled=False)
 a=out2[0]; v=~np.ma.getmaskarray(a); vals=a.data[v]
 dev=np.isin(vals,[21,22,23,24]).sum(); water=np.isin(vals,[11]).sum()
 print('touched valid',int(v.sum()),'dev',int(dev),'water',int(water),'all pct',float(100*dev/v.sum()),'nonwater pct',float(100*dev/(v.sum()-water)))
