import os, json, math
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.features import geometry_window, geometry_mask
from rasterio.windows import Window
from rasterio.warp import transform_geom
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
c=gpd.read_file(root/'counties.geojson')
king=c[(c['GEOID'].astype(str).str.zfill(5)=='53033') & (c['NAME']=='King')].copy()
print('King boundary rows',len(king),'geometry valid',king.geometry.is_valid.tolist(),'area census',king['CENSUSAREA'].tolist(),'bounds4326',king.total_bounds)
with rasterio.open(root/'landcover_wa.tif') as ds:
 print('raster versions?')
 geom=king.to_crs(ds.crs).geometry.iloc[0]
 win=geometry_window(ds,[geom.__geo_interface__])
 print('window',win,'size',win.width,win.height)
 tr=ds.window_transform(win)
 data=ds.read(1,window=win)
 inside=geometry_mask([geom.__geo_interface__],out_shape=data.shape,transform=tr,invert=True,all_touched=False)
 validmask=ds.read_masks(1,window=win)>0
 inside_n=inside.sum(); valid=inside & validmask
 vals,counts=np.unique(data[valid],return_counts=True)
 print('inside cells',int(inside_n),'valid',int(valid.sum()),'nodatainside',int((inside&~validmask).sum()))
 print('classes',list(zip(vals.tolist(),counts.tolist())))
 print('transform',tr)
