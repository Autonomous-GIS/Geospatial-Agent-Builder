import os,pathlib,math,numpy as np,rasterio,fiona
from rasterio.features import rasterize
from rasterio.transform import Affine
from rasterio.windows import Window
from rasterio.warp import reproject,Resampling
from shapely.geometry import shape,mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from collections import Counter
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
with fiona.open(root/'counties.geojson') as fc:
 f=next(x for x in fc if x['properties'].get('GEOID')=='04005'); gsrc=shape(f['geometry']); crs=fc.crs_wkt or fc.crs
with rasterio.open(root/'landcover_az.tif') as lc,rasterio.open(root/'elevation_az.tif') as evs,rasterio.open(ws/'joint_coverage.tif') as out:
 g=shp_transform(Transformer.from_crs(crs,lc.crs,always_xy=True).transform,gsrc)
 tx=lc.transform; col0=round((out.transform.c-tx.c)/tx.a); row0=round((tx.f-out.transform.f)/(-tx.e))
 totals=Counter(); out_counts=Counter(); geom=mapping(g)
 for r in range(0,out.height,256):
  h=min(256,out.height-r); tr=out.transform*Affine.translation(0,r)
  aoi=rasterize([(geom,1)],out_shape=(h,out.width),transform=tr,fill=0,all_touched=True,dtype='uint8').astype(bool)
  win=Window(col0,row0+r,out.width,h); lv=lc.read_masks(1,window=win,boundless=True)>0
  ev=np.full((h,out.width),evs.nodata,dtype='float32')
  reproject(source=rasterio.band(evs,1),destination=ev,src_transform=evs.transform,src_crs=evs.crs,src_nodata=evs.nodata,dst_transform=tr,dst_crs=lc.crs,dst_nodata=evs.nodata,resampling=Resampling.nearest,init_dest_nodata=True)
  vv=np.isfinite(ev)&(ev!=evs.nodata); totals['aoi']+=int(aoi.sum()); totals['landcover']+=int((aoi&lv).sum()); totals['elevation']+=int((aoi&vv).sum()); totals['joint']+=int((aoi&lv&vv).sum())
  ov=out.read(1,window=Window(0,r,out.width,h)); out_counts.update(zip(*np.unique(ov,return_counts=True)))
print('all_touched',dict(totals),'joint_pct',totals['joint']/totals['aoi']*100)
print('raster_output_counts_all',dict(out_counts))
