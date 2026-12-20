import os,pathlib,json,rasterio
from pyproj import CRS,Transformer
from shapely.geometry import shape
from shapely import transform
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
fc=json.load(open(D/'counties.geojson')); ft=next(x for x in fc['features'] if x['properties']['GEOID']=='12086')
g=shape(ft['geometry']); src=CRS.from_user_input(fc['crs']['properties']['name'])
with rasterio.open(D/'landcover_fl.tif') as ds:
 tr=Transformer.from_crs(src,ds.crs,always_xy=True); pg=transform(g,tr.transform,interleaved=False)
 b=ds.bounds; print('projected county bounds',pg.bounds,'raster bounds',b)
 print('contains county bbox?', b.left<=pg.bounds[0] and b.bottom<=pg.bounds[1] and b.right>=pg.bounds[2] and b.top>=pg.bounds[3])
 print('county geom area sqkm (projected)',pg.area/1e6)
