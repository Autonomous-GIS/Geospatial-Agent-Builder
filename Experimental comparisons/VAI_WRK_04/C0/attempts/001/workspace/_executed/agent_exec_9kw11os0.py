import os, fiona, rasterio, numpy as np
from shapely.geometry import shape, mapping
from shapely.ops import transform, unary_union
from pyproj import Transformer
from rasterio.windows import from_bounds,Window
from rasterio.features import rasterize
D=os.environ['AGENT_DATA_DIR']
to=Transformer.from_crs(4326,5070,always_xy=True).transform
with fiona.open(D+'/counties.geojson') as s: county=transform(to,shape(next(f for f in s if f['properties']['GEOID']=='42027')['geometry']))
with fiona.open(D+'/tracts_pa.gpkg',layer='tracts') as s: tg=[transform(to,shape(f['geometry'])) for f in s if f['properties']['STATEFP']=='42' and f['properties']['COUNTYFP']=='027']
u=unary_union(tg)
print('areas km2 county',county.area/1e6,'union',u.area/1e6,'intersect',county.intersection(u).area/1e6,'county outside tract',county.difference(u).area/1e6,'tract outside county',u.difference(county).area/1e6,'symdiff',county.symmetric_difference(u).area/1e6)
print('valid',county.is_valid,u.is_valid,'geom types',county.geom_type,u.geom_type)
with rasterio.open(D+'/landcover_pa.tif') as r:
 raw=from_bounds(*county.bounds,transform=r.transform); c0=max(0,int(np.floor(raw.col_off))); r0=max(0,int(np.floor(raw.row_off))); c1=min(r.width,int(np.ceil(raw.col_off+raw.width)));r1=min(r.height,int(np.ceil(raw.row_off+raw.height)))
 win=Window(c0,r0,c1-c0,r1-r0); a=r.read(1,window=win); trans=r.window_transform(win)
 def mk(g):return rasterize([(mapping(g),1)],out_shape=a.shape,transform=trans,all_touched=False,fill=0,dtype='uint8').astype(bool)
 cm,um=mk(county),mk(u)
 print('pixels county, union, inter, county not union, union not county',cm.sum(),um.sum(),(cm&um).sum(),(cm&~um).sum(),(um&~cm).sum())
 # accumulated overlap masks from individual polygons
 accum=np.zeros(a.shape,np.uint8)
 for g in tg: accum+=mk(g).astype(np.uint8)
 print('tract overlap pixels',np.sum(accum>1),'tract mask covered',np.sum(accum>0),'sum instances',accum.sum())
 print('dev mismatch counties outside union',np.sum(cm&~um&np.isin(a,[21,22,23,24])), 'dev union outside county',np.sum(um&~cm&np.isin(a,[21,22,23,24])))