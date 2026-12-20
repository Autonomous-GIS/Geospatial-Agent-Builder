import os,json,numpy as np,rasterio, math
from rasterio.features import rasterize
from rasterio.warp import reproject,Resampling,transform_geom
from rasterio.transform import from_origin
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
D=os.environ['AGENT_DATA_DIR']; feat=next(f for f in json.load(open(os.path.join(D,'counties.geojson')))['features'] if f['properties']['GEOID']=='48453'); geom=shape(feat['geometry'])
trans=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True).transform; gproj=shp_transform(trans,geom); minx,miny,maxx,maxy=gproj.bounds
res=30.0; left=math.floor(minx/res)*res; right=math.ceil(maxx/res)*res; bottom=math.floor(miny/res)*res; top=math.ceil(maxy/res)*res
width=int(round((right-left)/res)); height=int(round((top-bottom)/res)); tr=from_origin(left,top,res,res)
print('grid',width,height,'extent km', (right-left)/1000,(top-bottom)/1000)
mask=rasterize([(gproj,1)],out_shape=(height,width),transform=tr,fill=0,dtype='uint8').astype(bool)
ze=np.full((height,width),-9999,dtype='float32')
with rasterio.open(os.path.join(D,'elevation_tx.tif')) as src:
 reproject(source=rasterio.band(src,1),destination=ze,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=tr,dst_crs='EPSG:5070',dst_nodata=-9999,resampling=Resampling.bilinear)
valid=mask&(ze!=-9999)&np.isfinite(ze); q2=float(np.quantile(ze[valid],.25)); low=valid&(ze<=q2)
lc=np.zeros((height,width),dtype='uint8')
with rasterio.open(os.path.join(D,'landcover_tx.tif')) as src:
 reproject(source=rasterio.band(src,1),destination=lc,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=tr,dst_crs='EPSG:5070',dst_nodata=0,resampling=Resampling.nearest)
dev=np.isin(lc,[21,22,23,24]); area2=float((low&dev).sum()*res*res/1e6); devtotal=float((valid&dev).sum()*res*res/1e6)
print('valid',valid.sum(),'q2',q2,'low',low.sum(),'developed low', (low&dev).sum(),'area km2',area2,'devtotal',devtotal,'land classes',dict(zip(*[x.tolist() for x in np.unique(lc[mask],return_counts=True)])))
