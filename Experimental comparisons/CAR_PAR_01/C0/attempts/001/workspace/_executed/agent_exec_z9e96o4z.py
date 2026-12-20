import os,json, numpy as np, rasterio, math
from rasterio.warp import transform_bounds, reproject, Resampling, transform_geom
from rasterio.transform import from_origin
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from matplotlib.colors import LightSource, Normalize
from matplotlib import pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.ticker import FuncFormatter
from rasterio.features import geometry_mask
from scipy.ndimage import gaussian_filter

root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
features=json.load(open(root+'/counties.geojson'))['features']
pima=next(f for f in features if f['properties'].get('GEOID')=='04019')
geom_ll=shape(pima['geometry'])
crs='EPSG:26912'
tf=Transformer.from_crs('EPSG:4269',crs,always_xy=True)
geom=shp_transform(tf.transform,geom_ll)
minx,miny,maxx,maxy=geom.bounds
res=150.0; pad=6000
left=math.floor((minx-pad)/res)*res; top=math.ceil((maxy+pad)/res)*res
width=int(math.ceil((maxx+pad-left)/res)); height=int(math.ceil((top-(miny-pad))/res))
transform=from_origin(left,top,res,res)
arr=np.full((height,width),-9999,dtype='float32')
with rasterio.open(root+'/elevation_az.tif') as src:
 reproject(source=rasterio.band(src,1), destination=arr, src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=transform,dst_crs=crs,dst_nodata=-9999,resampling=Resampling.bilinear,num_threads=2)
inside=geometry_mask([geom.__geo_interface__],out_shape=arr.shape,transform=transform,invert=True)
valid=(arr!=-9999)&inside
# scrub any small source holes and smooth only to avoid pixel noise
vals=arr[valid]
print('grid',arr.shape,'valid',valid.sum(),'bounds m',geom.bounds,'elev',np.percentile(vals,[0,1,50,99,100]))
# Fill outside for hillshade boundary safe; don't allow outside to bleed into map
filled=arr.copy(); filled[~valid]=np.nan
# nearest propagation through invalids for gradients, then mask result
from scipy.ndimage import distance_transform_edt
inds=distance_transform_edt(~valid,return_distances=False,return_indices=True)
elev=filled.copy(); elev[~valid]=filled[tuple(i[~valid] for i in inds)]
# mild smoothing at grid scale
# Visual bounds
vmin,vmax=200,2800
cmap=plt.get_cmap('gist_earth')
# Palette slightly adjusted: gist_earth lower colors in brown/green, light top
norm=Normalize(vmin=vmin,vmax=vmax)
extent=[left,left+width*res,top-height*res,top]
# projection coord labels helper
