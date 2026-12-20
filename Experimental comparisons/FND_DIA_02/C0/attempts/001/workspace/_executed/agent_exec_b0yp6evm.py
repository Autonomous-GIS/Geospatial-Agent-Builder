import os,json, numpy as np, rasterio, csv
from pathlib import Path
from shapely.geometry import shape, mapping
from rasterio.warp import transform_geom, reproject, Resampling
from rasterio.windows import from_bounds, Window
from rasterio.features import geometry_mask
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
feat=next(x for x in json.load(open(D/'counties.geojson'))['features'] if x['properties'].get('NAME')=='Travis' and x['properties'].get('STATEFP')=='48')
geom_ll=feat['geometry']
with rasterio.open(D/'landcover_tx.tif') as lc, rasterio.open(D/'elevation_tx.tif') as elev:
 geom_lc=transform_geom('OGC:CRS84',lc.crs,geom_ll)
 from shapely.geometry import shape
 gl=shape(geom_lc)
 win=from_bounds(*gl.bounds,transform=lc.transform).round_offsets().round_lengths()
 # clip to LC dims
 win=win.intersection(Window(0,0,lc.width,lc.height))
 print('win',win)
 lcarr=lc.read(1,window=win)
 trans=lc.window_transform(win)
 county=geometry_mask([geom_lc],out_shape=lcarr.shape,transform=trans,invert=True,all_touched=False)
 elevarr=np.full(lcarr.shape,np.nan,dtype=np.float32)
 reproject(source=rasterio.band(elev,1),destination=elevarr,src_transform=elev.transform,src_crs=elev.crs,src_nodata=elev.nodata,dst_transform=trans,dst_crs=lc.crs,dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
 valid=county & (lcarr!=lc.nodata) & np.isfinite(elevarr)
 dev=valid & np.isin(lcarr,[21,22,23,24]); other=valid & ~np.isin(lcarr,[21,22,23,24])
 print('shape',lcarr.shape,'valid',valid.sum(),'developed',dev.sum(),'other',other.sum(),'mask county',county.sum(),'elevvalid',np.isfinite(elevarr).sum())
 for name,mask in [('Developed',dev),('Other',other)]:
  x=elevarr[mask]
  print(name,len(x),x.mean(),x.std(),np.median(x),x.min(),x.max())
