import os
from pathlib import Path
import fiona,rasterio,numpy as np
from rasterio.features import rasterize
from rasterio.windows import from_bounds,Window
from rasterio.warp import transform_geom
from shapely.geometry import shape
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
with fiona.open(w/'maricopa_developed.gpkg') as v: fs=[dict(x) for x in v]; crs=v.crs_wkt or v.crs
with rasterio.open(d/'landcover_az.tif') as ras:
 for feat in (fs[0],fs[len(fs)//2],fs[-1]):
  geom=transform_geom(crs,ras.crs,feat['geometry']); b=shape(geom).bounds
  fw=from_bounds(*b,transform=ras.transform)
  c0=max(0,int(np.floor(fw.col_off))); r0=max(0,int(np.floor(fw.row_off)))
  c1=min(ras.width,int(np.ceil(fw.col_off+fw.width))); r1=min(ras.height,int(np.ceil(fw.row_off+fw.height)))
  win=Window(c0,r0,c1-c0,r1-r0)
  a=ras.read(1,window=win); valid=ras.read_masks(1,window=win)>0
  m=rasterize([(geom,1)],out_shape=a.shape,transform=ras.window_transform(win),fill=0,all_touched=False).astype(bool)
  den=int((m&valid).sum()); num=int((m&valid&np.isin(a,[21,22,23,24])).sum()); p=feat['properties']
  print(p['GEOID'],den,num,p['VALID_PIX'],p['DEV_PIX'],den==p['VALID_PIX'] and num==p['DEV_PIX'])