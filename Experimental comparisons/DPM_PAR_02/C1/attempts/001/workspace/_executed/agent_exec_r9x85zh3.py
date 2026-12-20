import os, json, math
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import from_bounds, Window
from rasterio.features import geometry_mask
from rasterio.warp import transform_bounds, transform_geom, reproject, Resampling
from shapely.geometry import shape

root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
geo=json.load(open(root/'counties.geojson'))
feat=next(f for f in geo['features'] if f['properties'].get('GEOID')=='12086')
county_geom=feat['geometry']; src_geo_crs='EPSG:4326'
# Land-cover source defines the analysis grid; retain its native 30 m Albers grid.
with rasterio.open(root/'landcover_fl.tif') as lc:
    target_crs=lc.crs
    bounds=transform_bounds(src_geo_crs,target_crs,*shape(county_geom).bounds,densify_pts=21)
    raw=from_bounds(*bounds,transform=lc.transform)
    c0=max(0,math.floor(raw.col_off)); r0=max(0,math.floor(raw.row_off))
    c1=min(lc.width,math.ceil(raw.col_off+raw.width)); r1=min(lc.height,math.ceil(raw.row_off+raw.height))
    win=Window(c0,r0,c1-c0,r1-r0)
    transform=lc.window_transform(win); width=int(win.width); height=int(win.height)
    # County mask based on pixel centers (standard rasterization convention).
    geom_proj=transform_geom(src_geo_crs,target_crs,county_geom,precision=-1)
    inside=geometry_mask([geom_proj],out_shape=(height,width),transform=transform,invert=True,all_touched=False)
    land=lc.read(1,window=win)
    lc_nodata=lc.nodata if lc.nodata is not None else 0
    land[~inside]=lc_nodata
    lc_profile=lc.profile.copy()
    lc_profile.update(driver='GTiff',width=width,height=height,transform=transform,count=1,nodata=lc_nodata,compress='deflate',predictor=2,tiled=True,blockxsize=256,blockysize=256)
    lc_path=out/'miami_landcover.tif'
    with rasterio.open(lc_path,'w',**lc_profile) as dst:
        dst.write(land,1)
        dst.set_band_description(1,'Land cover (categorical)')
        dst.update_tags(county='Miami-Dade County, Florida',GEOID='12086',resampling='nearest/native grid',mask_rule='pixel center within county')

# Warp elevation directly onto the same exact grid. Bilinear is appropriate for continuous elevation.
elev_path=out/'miami_elevation.tif'
with rasterio.open(root/'elevation_fl.tif') as src:
    elev=np.full((height,width),src.nodata if src.nodata is not None else -9999.0,dtype=np.float32)
    reproject(source=rasterio.band(src,1),destination=elev,
        src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,
        dst_transform=transform,dst_crs=target_crs,dst_nodata=src.nodata if src.nodata is not None else -9999.0,
        resampling=Resampling.bilinear,init_dest_nodata=True)
    enodata=src.nodata if src.nodata is not None else -9999.0
    elev[~inside]=enodata
    ep=lc_profile.copy(); ep.update(dtype='float32',nodata=enodata,predictor=3)
    with rasterio.open(elev_path,'w',**ep) as dst:
        dst.write(elev,1)
        dst.set_band_description(1,'Elevation (bilinear resampled)')
        dst.update_tags(county='Miami-Dade County, Florida',GEOID='12086',resampling='bilinear',mask_rule='pixel center within county')

meta={
 'area':{'name':'Miami-Dade County, Florida','GEOID':'12086','source':'counties.geojson'},
 'grid':{'crs':target_crs.to_string(),'crs_wkt':target_crs.to_wkt(),'transform':[transform.a,transform.b,transform.c,transform.d,transform.e,transform.f],
         'width':width,'height':height,'resolution_map_units':[transform.a,abs(transform.e)],'bounds':[transform.c,transform.f+height*transform.e,transform.c+width*transform.a,transform.f],
         'pixel_interpretation':'Area','source_grid':'landcover_fl.tif; native 30 m EPSG:5070 grid cropped to county bounding box'},
 'mask':{'geometry':'Miami-Dade County polygon','rule':'pixel center within county; pixels outside are NoData'},
 'outputs':{
   'miami_elevation.tif':{'source':'elevation_fl.tif','resampling':'bilinear','dtype':'float32','nodata':float(enodata),'meaning':'continuous elevation'},
   'miami_landcover.tif':{'source':'landcover_fl.tif','resampling':'none; native grid retained','dtype':'uint8','nodata':int(lc_nodata),'meaning':'categorical land-cover classes'}
 }
}
with open(out/'grid_metadata.json','w') as f: json.dump(meta,f,indent=2)
print('created',out,'grid',width,height,'inside',int(inside.sum()),'county coverage proportion',float(inside.mean()))