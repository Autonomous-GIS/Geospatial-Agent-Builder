import rasterio, json, os, numpy as np
from rasterio.warp import transform_geom, reproject, Resampling
from rasterio.features import geometry_window, geometry_mask
from rasterio.windows import transform as win_transform
from shapely.geometry import shape, box
from shapely.ops import transform as shp_transform
from pyproj import Transformer
root=os.environ['AGENT_DATA_DIR']
f=next(f for f in json.load(open(os.path.join(root,'counties.geojson')))['features'] if f['properties'].get('GEOID')=='42027')
geom=shape(f['geometry'])
with rasterio.open(os.path.join(root,'landcover_pa.tif')) as lc:
 g5070=shape(transform_geom('EPSG:4326',lc.crs,f['geometry']))
 print('county bounds 5070',g5070.bounds,'area km2',g5070.area/1e6)
 print('intersection coverage landcover',g5070.intersection(box(*lc.bounds)).area/g5070.area)
 win=geometry_window(lc,[g5070.__geo_interface__]); print('window',win, 'size',win.width,win.height)
 land=lc.read(1,window=win)
 aff=win_transform(win,lc.transform)
 mask=geometry_mask([g5070.__geo_interface__],out_shape=land.shape,transform=aff,invert=True)
 print('inside',mask.sum(),'valid LC',np.unique(land[mask],return_counts=True))
 # warp elevation to cropped target grid
 with rasterio.open(os.path.join(root,'elevation_pa.tif')) as el:
  elev=np.full(land.shape,-9999,dtype='float32')
  reproject(rasterio.band(el,1),elev,src_transform=el.transform,src_crs=el.crs,src_nodata=el.nodata,dst_transform=aff,dst_crs=lc.crs,dst_nodata=-9999,resampling=Resampling.bilinear,init_dest_nodata=True)
  good=mask & (land!=lc.nodata) & np.isfinite(elev)&(elev!=-9999)
  print('elev coverage inside',((mask)&(elev!=-9999)).sum(), 'both',good.sum())
  print('elev stats',np.percentile(elev[good],[0,25,50,75,100]),np.mean(elev[good]))
