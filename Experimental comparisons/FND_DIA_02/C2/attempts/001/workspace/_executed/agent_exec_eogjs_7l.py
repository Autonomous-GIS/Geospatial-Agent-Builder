import os, rasterio, geopandas as gpd, numpy as np
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds, Window
from rasterio.warp import reproject, Resampling
from rasterio.windows import bounds as win_bounds
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(p/'counties.geojson'); geom=g.loc[g.NAME.eq('Travis County')].to_crs('EPSG:5070').geometry.iloc[0]
with rasterio.open(p/'landcover_tx.tif') as lc:
 win=rasterio.windows.from_bounds(*geom.bounds, transform=lc.transform).round_offsets().round_lengths()
 win=win.intersection(Window(0,0,lc.width,lc.height))
 arr=lc.read(1,window=win)
 tr=lc.window_transform(win)
 inside=geometry_mask([geom.__geo_interface__],out_shape=arr.shape,transform=tr,invert=True,all_touched=False)
 valid=(arr!=lc.nodata)&inside
 print('window',win,'shape',arr.shape,'county pixels',int(inside.sum()),'lc valid',int(valid.sum()))
 vals,cnt=np.unique(arr[valid],return_counts=True)
 print('codes counts',dict(zip(vals.tolist(),cnt.tolist())))
 print('landcover native grid',lc.crs,lc.transform,lc.res)
 # output values, warp elevation to local land cover window
 with rasterio.open(p/'elevation_tx.tif') as dem:
  print('dem metadata',dem.tags(),dem.profile)
  dst=np.full(arr.shape,np.nan,dtype='float32')
  reproject(source=rasterio.band(dem,1),destination=dst,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=tr,dst_crs=lc.crs,dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
  elevok=np.isfinite(dst)&(dst!=dem.nodata)
  complete=valid&elevok
  print('elev values projected valid',int(elevok.sum()),'complete',int(complete.sum()),'inside no lc',int((inside&~(arr!=lc.nodata)).sum()),'inside no elev among lc',int((valid&~elevok).sum()))
  dev=np.isin(arr,[21,22,23,24])
  for key,m in [('Developed',complete&dev),('Other',complete&~dev)]:
   x=dst[m]
   print(key,'n',x.size,'mean',float(x.mean()),'std',float(x.std()),'minmax',float(x.min()),float(x.max()),'median',float(np.median(x)))
  print('valid extent edge stats')
