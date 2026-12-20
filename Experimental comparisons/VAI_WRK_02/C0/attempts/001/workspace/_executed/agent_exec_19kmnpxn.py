import os, json, math
from pathlib import Path
import numpy as np, rasterio
from rasterio.windows import from_bounds, Window
from rasterio.features import rasterize
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from shapely.geometry import shape, mapping
from shapely.ops import transform as geom_transform
from pyproj import Transformer

srcdir=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
with open(srcdir/'counties.geojson') as f: fc=json.load(f)
feature=next(x for x in fc['features'] if x['properties'].get('GEOID')=='04005')
county=shape(feature['geometry'])
with rasterio.open(srcdir/'landcover_az.tif') as lc, rasterio.open(srcdir/'elevation_az.tif') as el:
    target_crs=lc.crs
    project=Transformer.from_crs('EPSG:4326',target_crs,always_xy=True).transform
    county_proj=geom_transform(project,county)
    # county bounding box clipped against land-cover raster footprint
    bb=county_proj.bounds
    raw=from_bounds(*bb, transform=lc.transform)
    row0=max(0,math.floor(raw.row_off)); col0=max(0,math.floor(raw.col_off))
    row1=min(lc.height,math.ceil(raw.row_off+raw.height)); col1=min(lc.width,math.ceil(raw.col_off+raw.width))
    win=Window(col0,row0,col1-col0,row1-row0)
    trans=lc.window_transform(win); h,w=int(win.height),int(win.width)
    county_mask=rasterize([(mapping(county_proj),1)],out_shape=(h,w),transform=trans,fill=0,dtype='uint8',all_touched=False)
    lc_mask=(lc.read_masks(1,window=win)>0)
    # Warp only the cropped target window and preserve nearest-neighbour validity semantics.
    with WarpedVRT(el, crs=lc.crs, transform=lc.transform, width=lc.width, height=lc.height,
                   resampling=Resampling.nearest, src_nodata=el.nodata, nodata=0) as vrt:
        elev_mask=(vrt.read_masks(1,window=win)>0)
    county_n=int(county_mask.sum())
    lc_in=int(np.count_nonzero(county_mask & lc_mask))
    el_in=int(np.count_nonzero(county_mask & elev_mask))
    joint=county_mask.astype(bool)&lc_mask&elev_mask
    joint_n=int(joint.sum())
    print('dims',h,w,'window',win,'valid counts',county_n,lc_in,el_in,joint_n,'%county',joint_n/county_n*100, 'garea',county_proj.area)
    print('joint checks',np.count_nonzero(joint & ~lc_mask),np.count_nonzero(joint & ~elev_mask),'masks',lc_mask.sum(),elev_mask.sum())
    # save binary coverage at land-cover resolution; bounding window of county
    profile=lc.profile.copy(); profile.update(driver='GTiff',height=h,width=w,transform=trans,count=1,dtype='uint8',nodata=None,compress='deflate',predictor=1,tiled=True,blockxsize=512,blockysize=512)
    tif=out/'joint_coverage.tif'
    with rasterio.open(tif,'w',**profile) as dst:
        dst.write(joint.astype('uint8'),1)
        dst.set_band_description(1,'1 = inside Coconino County and valid in both input rasters; 0 = otherwise')
        dst.update_tags(AREA='Coconino County, Arizona',GRID='landcover_az.tif grid; EPSG:5070; 30 m',METHOD='County mask rasterized by pixel-center inclusion; elevation validity nearest-neighbor aligned to land-cover grid.')
    metrics={'county_n':county_n,'landcover_n':lc_in,'elevation_n':el_in,'joint_n':joint_n,'geom_area':county_proj.area,'pixelarea':abs(lc.transform.a*lc.transform.e),'width':w,'height':h,'transform':list(trans)[:6]}
print('wrote',tif,tif.stat().st_size)
