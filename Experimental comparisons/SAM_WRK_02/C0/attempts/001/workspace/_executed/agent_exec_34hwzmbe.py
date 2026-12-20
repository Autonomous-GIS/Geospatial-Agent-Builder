import os, json, math, csv
from pathlib import Path
import numpy as np, rasterio
from rasterio.warp import reproject, Resampling, transform_geom
from rasterio.windows import from_bounds, Window
from rasterio.features import geometry_mask
from shapely.geometry import shape, mapping
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True)
fc=json.load(open(root/'counties.geojson')); feature=next(f for f in fc['features'] if f['properties'].get('GEOID')=='53033'); geom_ll=shape(feature['geometry'])
with rasterio.open(root/'landcover_wa.tif') as lc, rasterio.open(root/'elevation_wa.tif') as dem:
 geom5070=transform_geom('EPSG:4326',lc.crs,mapping(geom_ll),precision=8)
 w=from_bounds(*shape(geom5070).bounds,transform=lc.transform)
 r0=max(0,math.floor(w.row_off)); c0=max(0,math.floor(w.col_off)); r1=min(lc.height,math.ceil(w.row_off+w.height)); c1=min(lc.width,math.ceil(w.col_off+w.width))
 core=Window(c0,r0,c1-c0,r1-r0); ext=Window(max(0,c0-1),max(0,r0-1),min(lc.width,c1+1)-max(0,c0-1),min(lc.height,r1+1)-max(0,r0-1))
 lc_arr=lc.read(1,window=core); tr_core=lc.window_transform(core)
 inside=geometry_mask([geom5070],out_shape=lc_arr.shape,transform=tr_core,invert=True,all_touched=False)
 elev=np.full((int(ext.height),int(ext.width)),np.nan,dtype=np.float32); tr_ext=lc.window_transform(ext)
 reproject(source=rasterio.band(dem,1),destination=elev,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=tr_ext,dst_crs=lc.crs,dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
 z=elev
 zx=((z[:-2,2:]+2*z[1:-1,2:]+z[2:,2:])-(z[:-2,:-2]+2*z[1:-1,:-2]+z[2:,:-2]))/(8*30.)
 zy=((z[2:,:-2]+2*z[2:,1:-1]+z[2:,2:])-(z[:-2,:-2]+2*z[:-2,1:-1]+z[:-2,2:]))/(8*30.)
 valid_neigh=np.isfinite(z[:-2,:-2])&np.isfinite(z[:-2,1:-1])&np.isfinite(z[:-2,2:])&np.isfinite(z[1:-1,:-2])&np.isfinite(z[1:-1,1:-1])&np.isfinite(z[1:-1,2:])&np.isfinite(z[2:,:-2])&np.isfinite(z[2:,1:-1])&np.isfinite(z[2:,2:])
 sl=np.degrees(np.arctan(np.hypot(zx,zy))); sv=valid_neigh
 accepted=np.isin(lc_arr,[11,12,21,22,23,24,31,41,42,43,52,71,81,82,90,95]); forest=np.isin(lc_arr,[41,42,43])
 valid=inside&accepted&sv&np.isfinite(sl)
 print('window',lc_arr.shape,'coverage',inside.sum(),valid.sum(),'valid slope min/max',sl[valid].min(),sl[valid].max())
 for label,m in [('Forested',forest),('Other land cover',~forest)]:
  x=sl[valid&m]; print(label,len(x),x.mean(),np.median(x),np.percentile(x,90),np.percentile(x,95), np.mean(x>=15)*100,np.mean(x>=30)*100,len(x)*.0009)
