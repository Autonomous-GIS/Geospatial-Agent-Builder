import os,json,numpy as np,rasterio
from rasterio.features import geometry_window, geometry_mask
from rasterio.warp import reproject, Resampling
from rasterio.vrt import WarpedVRT
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from rasterio.windows import Window

indir=os.environ['AGENT_DATA_DIR']; outdir=os.environ['AGENT_WORKSPACE']
features=json.load(open(os.path.join(indir,'counties.geojson')))['features']
feat=next(f for f in features if f['properties'].get('NAME')=='Miami-Dade' and f['properties'].get('STATEFP')=='12')
geom=shape(feat['geometry'])
tr=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True)
geom5070=shp_transform(tr.transform,geom)
geomj=geom5070.__geo_interface__
landpath=os.path.join(indir,'landcover_fl.tif'); elevpath=os.path.join(indir,'elevation_fl.tif')
with rasterio.open(landpath) as land:
    win=geometry_window(land,[geomj])
    win=Window(int(win.col_off),int(win.row_off),int(win.width),int(win.height))
    transform=land.window_transform(win); width,height=int(win.width),int(win.height)
    raw=land.read(1,window=win)
    inside=geometry_mask([geomj],out_shape=(height,width),transform=transform,invert=True,all_touched=False)
    lc=raw.copy(); lc[~inside]=0
    lc_nodata=land.nodata
    profile=land.profile.copy()

# Warp elevation onto precisely the same target grid; bilinear for continuous elevation.
elev_nodata=-9999.0
arr=np.full((height,width),elev_nodata,dtype=np.float32)
with rasterio.open(elevpath) as src:
    reproject(source=rasterio.band(src,1),destination=arr,
        src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,
        dst_transform=transform,dst_crs='EPSG:5070',dst_nodata=elev_nodata,
        resampling=Resampling.bilinear,init_dest_nodata=True,num_threads=2)
arr[~inside]=elev_nodata

common=dict(driver='GTiff',width=width,height=height,count=1,crs='EPSG:5070',transform=transform,tiled=True,blockxsize=256,blockysize=256,compress='deflate',predictor=2,bigtiff='IF_SAFER')
p1=os.path.join(outdir,'miami_elevation.tif')
pe=common|dict(dtype='float32',nodata=elev_nodata,compress='deflate',predictor=3)
with rasterio.open(p1,'w',**pe) as dst:
 dst.write(arr,1); dst.set_band_description(1,'Elevation; bilinearly resampled to EPSG:5070 30 m grid')
 dst.update_tags(area='Miami-Dade County, Florida',source='elevation_fl.tif',resampling='bilinear')
p2=os.path.join(outdir,'miami_landcover.tif')
pl=common|dict(dtype='uint8',nodata=0,predictor=2)
with rasterio.open(p2,'w',**pl) as dst:
 dst.write(lc,1); dst.set_band_description(1,'Land-cover class; native 30 m categorical grid')
 dst.update_tags(area='Miami-Dade County, Florida',source='landcover_fl.tif',resampling='none (native grid)')

valid_e=(arr!=elev_nodata)&inside
valid_l=(lc!=0)&inside
meta={
 'area':{'county':'Miami-Dade','state':'Florida','geoid':feat['properties']['GEOID']},
 'crs':'EPSG:5070', 'grid':{'width':width,'height':height,'transform':list(transform)[:6], 'pixel_size_m':[30,-30], 'bounds':{'left':transform.c,'top':transform.f,'right':transform.c+width*transform.a,'bottom':transform.f+height*transform.e}, 'alignment':'Both rasters use the identical snapped native land-cover grid.'},
 'masking':{'geometry_source':'counties.geojson','selection':'Miami-Dade County, GEOID 12086','pixel_rule':'Pixel center within county; pixels outside county set to each raster nodata.'},
 'rasters':{
  'miami_elevation.tif':{'source':'elevation_fl.tif','dtype':'float32','nodata':elev_nodata,'resampling':'bilinear','valid_pixels':int(valid_e.sum()),'units':'source elevation units (not specified in input metadata)'},
  'miami_landcover.tif':{'source':'landcover_fl.tif','dtype':'uint8','nodata':0,'resampling':'nearest/native (no resampling; exact land-cover grid)','valid_nonzero_pixels':int(valid_l.sum()),'class_values':sorted(int(x) for x in np.unique(lc[valid_l]))}
 },
 'joint_analysis_note':'Same CRS, dimensions, affine transform, pixel size, and county mask. Elevation was reprojected to the land-cover grid.'
}
with open(os.path.join(outdir,'grid_metadata.json'),'w') as f: json.dump(meta,f,indent=2)
print('created',width,height,'inside',int(inside.sum()),'elev valid',int(valid_e.sum()),'land valid',int(valid_l.sum()),'classes',meta['rasters']['miami_landcover.tif']['class_values'])