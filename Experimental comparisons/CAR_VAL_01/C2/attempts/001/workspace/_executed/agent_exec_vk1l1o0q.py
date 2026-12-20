import os, json, csv
from pathlib import Path
import geopandas as gpd, rasterio, numpy as np
from rasterio.features import geometry_window, geometry_mask
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
c=gpd.read_file(root/'counties.geojson'); k=c[(c.GEOID.astype(str).str.zfill(5)=='53033')&(c.NAME=='King')]
with rasterio.open(root/'landcover_wa.tif') as ds:
 g=k.to_crs(ds.crs).geometry.iloc[0]; win=geometry_window(ds,[g.__geo_interface__]); tr=ds.window_transform(win); a=ds.read(1,window=win)
 inside=geometry_mask([g.__geo_interface__],out_shape=a.shape,transform=tr,invert=True)
 valid=inside&(ds.read_masks(1,window=win)>0)
 u,n=np.unique(a[valid],return_counts=True); area_pixel=abs(ds.transform.a*ds.transform.e-ds.transform.b*ds.transform.d)
 print('projected county polygon km2',g.area/1e6)
 print('census reported land area km2',float(k.CENSUSAREA.iloc[0])*2.589988110336)
 print('included cells',int(valid.sum()),'area km2',valid.sum()*area_pixel/1e6,'sqmi',valid.sum()*area_pixel/1e6/2.589988110336,'nodata',int((inside&~(ds.read_masks(1,window=win)>0)).sum()))
 print('class sum',int(n.sum()),'distinct codes',u.tolist(),'sum percent',sum(n)/valid.sum())
 print('raster metadata',ds.tags(),ds.nodata,ds.crs,ds.res)
print('csv exists', (ws/'king_landcover_areas.csv').exists(), 'image bytes',(ws/'king_landcover_map.png').stat().st_size)
