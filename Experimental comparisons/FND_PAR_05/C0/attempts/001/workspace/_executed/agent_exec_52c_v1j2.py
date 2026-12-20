# inspect spatial gradient by western/eastern county halves using projected split polygons
import os,json,numpy as np,rasterio
from shapely.geometry import shape,box,mapping
from shapely.ops import transform as shpt
from pyproj import Transformer
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds,Window
from rasterio.warp import reproject,Resampling
from scipy.ndimage import convolve
D=os.environ['AGENT_DATA_DIR']; ft=next(f for f in json.load(open(D+'/counties.geojson'))['features'] if f['properties']['GEOID']=='53033'); g=shape(ft['geometry']); trans=Transformer.from_crs(4326,5070,always_xy=True).transform; gp=shpt(trans,g)
with rasterio.open(D+'/landcover_wa.tif') as lc:
 w=from_bounds(*gp.bounds,transform=lc.transform).round_offsets().round_lengths(); w=Window(int(w.col_off),int(w.row_off),int(w.width),int(w.height)); arr=lc.read(1,window=w); t=lc.window_transform(w); cm=geometry_mask([mapping(gp)],out_shape=arr.shape,transform=t,invert=True)
 z=np.full(arr.shape,-9999,np.float32)
 with rasterio.open(D+'/elevation_wa.tif') as dem: reproject(rasterio.band(dem,1),z,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=t,dst_crs=lc.crs,dst_nodata=-9999,resampling=Resampling.bilinear)
 v=z!=-9999; n=convolve(v.astype(np.uint8),np.ones((3,3),np.uint8),mode='constant'); z=np.where(v,z,0)
 dx=convolve(z,np.array([[-1,0,1],[-2,0,2],[-1,0,1]],np.float32)/240,mode='nearest'); dy=convolve(z,np.array([[1,2,1],[0,0,0],[-1,-2,-1]],np.float32)/240,mode='nearest'); sl=np.hypot(dx,dy)*100
 dev=cm&np.isin(arr,[21,22,23,24])&(n==9)
 for desc,poly in [('west',g.intersection(box(-125,40,-121.8,50))),('east',g.intersection(box(-121.8,40,-116,50)))]:
  mask=geometry_mask([mapping(shpt(trans,poly))],out_shape=arr.shape,transform=t,invert=True)&dev
  print(desc,'dev',mask.sum(), 'share developed total',mask.sum()/dev.sum()*100)
  for th in [15,30]:print(' steep',th,(mask&(sl>=th)).sum(), 'fraction among steep', (mask&(sl>=th)).sum()/(dev&(sl>=th)).sum()*100 if (dev&(sl>=th)).sum() else 0,'within developed',100*(mask&(sl>=th)).sum()/mask.sum())