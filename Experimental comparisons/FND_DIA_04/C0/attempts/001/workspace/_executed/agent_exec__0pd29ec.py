import os, json, numpy as np, rasterio
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling, transform_geom
from shapely.geometry import shape
from pyproj import Geod
D=os.environ['AGENT_DATA_DIR']; geo=json.load(open(os.path.join(D,'counties.geojson'))); feat=next(f for f in geo['features'] if f['properties']['GEOID']=='48453'); geom4326=shape(feat['geometry'])
# method 1 native elevation grid
with rasterio.open(os.path.join(D,'elevation_tx.tif')) as elev:
 g1=transform_geom('EPSG:4326',elev.crs,feat['geometry'])
 win=from_bounds(*geom4326.bounds, transform=elev.transform).round_offsets().round_lengths()
 # slightly expanded window
 win=win.intersection(rasterio.windows.Window(0,0,elev.width,elev.height)); tr=elev.window_transform(win)
 z=elev.read(1,window=win); county=rasterize([(g1,1)],out_shape=z.shape,transform=tr,fill=0,dtype='uint8').astype(bool)
 valid=county & (z!=elev.nodata) & np.isfinite(z)
 print('native shape',z.shape,'n',valid.sum(),'elev range',np.nanmin(z[valid]),np.nanmax(z[valid]))
 vals=z[valid]; q1=float(np.quantile(vals,.25)); print('q1 native',q1)
 # warp LC into elevation grid
 with rasterio.open(os.path.join(D,'landcover_tx.tif')) as lc:
  lc_on_elev=np.zeros(z.shape,dtype='uint8')
  reproject(source=rasterio.band(lc,1),destination=lc_on_elev,src_transform=lc.transform,src_crs=lc.crs,src_nodata=lc.nodata,dst_transform=tr,dst_crs=elev.crs,dst_nodata=0,resampling=Resampling.nearest)
  u,c=np.unique(lc_on_elev[county],return_counts=True); print('lc classes',dict(zip(map(int,u),map(int,c))))
  # developed NLCD 21-24
  dev=np.isin(lc_on_elev,[21,22,23,24])
  # geodesic area per lat row
  geod=Geod(ellps='WGS84'); rows=np.arange(z.shape[0]); lat=tr.f+tr.e*(rows+.5); lon=tr.c
  area_m2=np.array([abs(geod.polygon_area_perimeter([lon,lon+tr.a,lon+tr.a,lon],[lat0,lat0,lat0+tr.e,lat0+tr.e])[0]) for lat0 in lat])
  low=valid & (z<=q1); dv=low & dev
  a1=area_m2[:,None] # broadcast
  print('method1 low cell count',low.sum(),'dev low count',dv.sum(),'area km2',float((dv*a1).sum()/1e6),'dev total area',float(((valid&dev)*a1).sum()/1e6),'classes development',np.unique(lc_on_elev[valid&dev],return_counts=True))
