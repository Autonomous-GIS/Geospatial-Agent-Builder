import os,pathlib,json,math
import numpy as np, rasterio
from rasterio.windows import Window
from rasterio.warp import reproject
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
gj=json.load(open(root/'counties.geojson'))
feature=next(f for f in gj['features'] if f['properties'].get('GEOID')=='12086')
geom=shape(feature['geometry'])
geom5070=shp_transform(Transformer.from_crs('OGC:CRS84','EPSG:5070',always_xy=True).transform,geom)
with rasterio.open(root/'landcover_fl.tif') as ref:
 win=rasterio.windows.from_bounds(*geom5070.bounds,transform=ref.transform)
 c0=max(0,int(np.floor(win.col_off))); r0=max(0,int(np.floor(win.row_off)))
 c1=min(ref.width,int(np.ceil(win.col_off+win.width))); r1=min(ref.height,int(np.ceil(win.row_off+win.height)))
 win=Window(c0,r0,c1-c0,r1-r0)
 transform=ref.window_transform(win); height,width=int(win.height),int(win.width)
 profile=ref.profile.copy(); profile.update(driver='GTiff',width=width,height=height,count=1,transform=transform,crs='EPSG:5070',dtype='uint8',nodata=0,compress='deflate',predictor=2,tiled=True,bigtiff='IF_SAFER')
 inside=geometry_mask([geom5070.__geo_interface__],out_shape=(height,width),transform=transform,invert=True,all_touched=False)
 lc=ref.read(1,window=win)
 # Explicitly retain only pixels inside county and valid by source nodata/mask.
 lc_valid=inside & (lc!=ref.nodata) & (ref.read_masks(1,window=win)>0)
 lc_out=np.zeros((height,width),dtype=np.uint8); lc_out[lc_valid]=lc[lc_valid]
 with rasterio.open(ws/'miami_landcover.tif','w',**profile) as dst:
  dst.write(lc_out,1); dst.update_tags(AREA_OR_POINT='Area',SOURCE_FILE='landcover_fl.tif',COUNTY_GEOID='12086',RESAMPLING='nearest',CLIP_RULE='pixel center inside county')
# Warp source elevation into precisely same grid and mask county
profile_e=profile.copy(); profile_e.update(dtype='float32',nodata=-9999.0,predictor=3)
dest=np.full((height,width),-9999.0,dtype=np.float32)
with rasterio.open(root/'elevation_fl.tif') as src:
 reproject(source=rasterio.band(src,1),destination=dest,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=transform,dst_crs='EPSG:5070',dst_nodata=-9999.0,resampling=Resampling.bilinear,init_dest_nodata=True,num_threads=2)
 elev_valid=inside & np.isfinite(dest) & (dest!=-9999.0)
 dest[~elev_valid]=-9999.0
 with rasterio.open(ws/'miami_elevation.tif','w',**profile_e) as dst_ds:
  dst_ds.write(dest,1); dst_ds.update_tags(AREA_OR_POINT='Area',SOURCE_FILE='elevation_fl.tif',COUNTY_GEOID='12086',RESAMPLING='bilinear',CLIP_RULE='pixel center inside county')
# summarize outputs and validations
summary={}
for name in ['miami_elevation.tif','miami_landcover.tif']:
 with rasterio.open(ws/name) as ds:
  a=ds.read(1,masked=True); vals=a.compressed()
  summary[name]={'crs':ds.crs.to_string(),'transform':list(ds.transform),'width':ds.width,'height':ds.height,'bounds':list(ds.bounds),'count':ds.count,'dtype':ds.dtypes[0],'nodata':ds.nodata,'valid_pixels':int(vals.size),'masked_pixels':int(a.mask.sum()),'valid_min':float(vals.min()) if vals.size else None,'valid_max':float(vals.max()) if vals.size else None,'unique_values':np.unique(vals).tolist() if name.endswith('landcover.tif') else None,'mask_flags':[[str(x) for x in flags] for flags in ds.mask_flag_enums]}
print(json.dumps(summary,indent=2))
assert summary['miami_landcover.tif']['crs']==summary['miami_elevation.tif']['crs']=='EPSG:5070'
assert summary['miami_landcover.tif']['transform']==summary['miami_elevation.tif']['transform']
assert summary['miami_landcover.tif']['width']==summary['miami_elevation.tif']['width'] and summary['miami_landcover.tif']['height']==summary['miami_elevation.tif']['height']
