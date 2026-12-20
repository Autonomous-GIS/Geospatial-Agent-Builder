import os,pathlib,json,numpy as np,rasterio
from rasterio.features import geometry_window,geometry_mask
from rasterio.warp import transform_geom,reproject,Resampling
from rasterio.windows import Window
from shapely.geometry import shape
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
f=next(x for x in json.load(open(root/'counties.geojson'))['features'] if x['properties'].get('GEOID')=='48453')
with rasterio.open(root/'landcover_tx.tif') as lc, rasterio.open(root/'elevation_tx.tif') as dem:
 geom=transform_geom('OGC:CRS84',lc.crs,f['geometry'])
 win=geometry_window(lc,[geom]).round_offsets().round_lengths()
 print('window',win,'shape',int(win.height),int(win.width),'transform',lc.window_transform(win))
 arr=lc.read(1,window=win,masked=True)
 inside=geometry_mask([geom],out_shape=arr.shape,transform=lc.window_transform(win),invert=True,all_touched=False)
 valid=inside & ~np.ma.getmaskarray(arr)
 print('land vals',dict(zip(*np.unique(arr.data[valid],return_counts=True))))
 # warp dem to LC window incl halo
 h,w=arr.shape
 dst=np.full((h,w),np.nan,dtype='float32')
 reproject(source=rasterio.band(dem,1),destination=dst,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=lc.window_transform(win),dst_crs=lc.crs,dst_nodata=np.nan,resampling=Resampling.bilinear)
 vals=dst[np.isfinite(dst)&inside]
 print('dem subset in units unknown',len(vals),np.nanmin(vals),np.nanpercentile(vals,[1,50,99]),np.nanmax(vals))
