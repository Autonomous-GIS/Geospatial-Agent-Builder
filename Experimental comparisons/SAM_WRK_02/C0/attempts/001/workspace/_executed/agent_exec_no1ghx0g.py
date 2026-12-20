import os, json, math, csv
from pathlib import Path
import numpy as np, rasterio
from rasterio.warp import reproject, Resampling, transform_geom
from rasterio.windows import from_bounds, Window
from rasterio.features import geometry_mask
from rasterio.transform import array_bounds
from shapely.geometry import shape, mapping
from pyproj import Transformer

root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True)
fc=json.load(open(root/'counties.geojson'))
feature=next(f for f in fc['features'] if f['properties'].get('GEOID')=='53033')
geom_ll=shape(feature['geometry'])
with rasterio.open(root/'landcover_wa.tif') as lc, rasterio.open(root/'elevation_wa.tif') as dem:
    geom5070=rasterio.warp.transform_geom('EPSG:4326',lc.crs,mapping(geom_ll),precision=8)
    # Window bounds, rounded to include all intersecting pixel cells, and clip raster extent
    w=from_bounds(*shape(geom5070).bounds, transform=lc.transform)
    r0=max(0,math.floor(w.row_off)); c0=max(0,math.floor(w.col_off))
    r1=min(lc.height,math.ceil(w.row_off+w.height)); c1=min(lc.width,math.ceil(w.col_off+w.width))
    core=Window(c0,r0,c1-c0,r1-r0)
    # one-cell buffer for Horn neighborhood
    ext=Window(max(0,c0-1),max(0,r0-1), min(lc.width,c1+1)-max(0,c0-1), min(lc.height,r1+1)-max(0,r0-1))
    lc_arr=lc.read(1,window=core)
    tr_core=lc.window_transform(core)
    inside=geometry_mask([geom5070],out_shape=lc_arr.shape,transform=tr_core,invert=True,all_touched=False)
    # Reproject DEM onto expanded land-cover-grid-aligned window
    elev=np.full((int(ext.height),int(ext.width)),np.nan,dtype=np.float32)
    tr_ext=lc.window_transform(ext)
    reproject(source=rasterio.band(dem,1),destination=elev,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=tr_ext,dst_crs=lc.crs,dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
    # Horn 3x3 gradients, elevations and target grid both in metres
    z=elev
    zx=((z[:-2,2:]+2*z[1:-1,2:]+z[2:,2:])-(z[:-2,:-2]+2*z[1:-1,:-2]+z[2:,:-2]))/(8*30.0)
    zy=((z[2:,:-2]+2*z[2:,1:-1]+z[2:,2:])-(z[:-2,:-2]+2*z[:-2,1:-1]+z[:-2,2:]))/(8*30.0)
    valid_neigh=np.isfinite(z[:-2,:-2])&np.isfinite(z[:-2,1:-1])&np.isfinite(z[:-2,2:])&np.isfinite(z[1:-1,:-2])&np.isfinite(z[1:-1,1:-1])&np.isfinite(z[1:-1,2:])&np.isfinite(z[2:,:-2])&np.isfinite(z[2:,1:-1])&np.isfinite(z[2:,2:])
    slope=np.degrees(np.arctan(np.hypot(zx,zy)))
    # ext begins exactly one pixel above/left of core unless at dataset edge; King safely away
    rowoff=r0-int(ext.row_off); coloff=c0-int(ext.col_off)
    sl=slope[rowoff:rowoff+lc_arr.shape[0],coloff:coloff+lc_arr.shape[1]]
    sv=valid_neigh[rowoff:rowoff+lc_arr.shape[0],coloff:coloff+lc_arr.shape[1]]
    # Valid NLCD-like classes and valid slope, within county
    forest_codes=[41,42,43]
    isforest=np.isin(lc_arr,forest_codes)
    accepted=np.isin(lc_arr,[11,12,21,22,23,24,31,41,42,43,52,71,81,82,90,95])
    valid=inside & accepted & sv & np.isfinite(sl)
    print('window',lc_arr.shape,'elev',elev.shape,'county cells',inside.sum(),'covered valid',valid.sum(),'slope range',sl[valid].min(),sl[valid].max())
    for name,m in [('Forested',isforest),('Other land cover',~isforest)]:
      sel=valid&m
      a=sl[sel]
      print(name, len(a), 'mean',a.mean(),'median',np.median(a),'p90',np.percentile(a,90),'mean deg, area',len(a)*900/1e6,'gte15',np.mean(a>=15)*100, 'gte30',np.mean(a>=30)*100)
