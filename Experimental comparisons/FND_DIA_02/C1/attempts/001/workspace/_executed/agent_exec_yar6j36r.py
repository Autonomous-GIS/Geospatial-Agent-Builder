import os,json,numpy as np,rasterio
from rasterio.warp import reproject,Resampling
from rasterio.windows import from_bounds, transform as window_transform
from rasterio.features import geometry_mask
from shapely.geometry import shape,mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from rasterio.windows import bounds as window_bounds
base=os.environ['AGENT_DATA_DIR']; work=os.environ['AGENT_WORKSPACE']
with open(os.path.join(base,'counties.geojson')) as f: gj=json.load(f)
feat=next(f for f in gj['features'] if f['properties'].get('NAME')=='Travis' and f['properties'].get('STATEFP')=='48')
geom=shape(feat['geometry'])
with rasterio.open(os.path.join(base,'landcover_tx.tif')) as lc:
 trans=Transformer.from_crs('EPSG:4326',lc.crs,always_xy=True).transform
 gproj=shp_transform(trans,geom)
 win=from_bounds(*gproj.bounds, transform=lc.transform).round_offsets().round_lengths()
 win=win.intersection(rasterio.windows.Window(0,0,lc.width,lc.height))
 print('window',win,'bounds',window_bounds(win,lc.transform))
 land=lc.read(1,window=win,masked=True)
 tr=window_transform(win,lc.transform); crs=lc.crs
 print('read shape',land.shape,'valid lc',land.count())
 county=geometry_mask([mapping(gproj)],out_shape=land.shape,transform=tr,invert=True,all_touched=False)
 print('county pixels',int(county.sum()))
 elev=np.full(land.shape,np.nan,dtype=np.float32)
 with rasterio.open(os.path.join(base,'elevation_tx.tif')) as es:
  reproject(source=rasterio.band(es,1),destination=elev,src_transform=es.transform,src_crs=es.crs,src_nodata=es.nodata,dst_transform=tr,dst_crs=crs,dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
 lcvalid=~np.ma.getmaskarray(land)
 ev=np.isfinite(elev)
 valid=county & lcvalid & ev
 cls=np.asarray(land.data)
 dev=np.isin(cls,[21,22,23,24])
 print('valid intersection',int(valid.sum()),'dev',int((valid&dev).sum()),'other',int((valid&~dev).sum()),'elev coverage missing inside lc county',int((county&lcvalid&~ev).sum()))
 for name,m in [('developed',valid&dev),('other',valid&~dev)]:
  x=elev[m]
  print(name,len(x),float(x.mean(dtype=np.float64)),float(x.std(dtype=np.float64)),float(x.min()),float(x.max()),np.percentile(x,[25,50,75]).tolist())
 print('classes county valid',dict(zip(*[a.tolist() for a in np.unique(cls[county&lcvalid],return_counts=True)])))
