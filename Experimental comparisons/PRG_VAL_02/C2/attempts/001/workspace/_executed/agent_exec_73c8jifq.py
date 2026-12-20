import os,pathlib,json,math,rasterio,numpy as np
from shapely.geometry import shape
from pyproj import CRS,Transformer
from shapely import transform
from rasterio.features import rasterize
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); fc=json.load(open(D/'counties.geojson')); ft=next(x for x in fc['features'] if x['properties']['GEOID']=='12086'); g=shape(ft['geometry']); src=CRS.from_user_input(fc['crs']['properties']['name'])
with rasterio.open(D/'landcover_fl.tif') as ds:
 p=transform(g,Transformer.from_crs(src,ds.crs,always_xy=True).transform,interleaved=False); t=ds.transform; inv=~t
 pts=[inv*(x,y) for x,y in [(p.bounds[0],p.bounds[1]),(p.bounds[0],p.bounds[3]),(p.bounds[2],p.bounds[1]),(p.bounds[2],p.bounds[3])]]
 c0=math.floor(min(x for x,y in pts));c1=math.ceil(max(x for x,y in pts));r0=math.floor(min(y for x,y in pts));r1=math.ceil(max(y for x,y in pts));w=rasterio.windows.Window(c0,r0,c1-c0,r1-r0); tr=ds.window_transform(w)
 val=ds.read(1,window=w); valid=ds.read_masks(1,window=w)>0
 inside=rasterize([(p,1)],out_shape=val.shape,transform=tr,all_touched=False,dtype='uint8')>0
 print('center polygon cells',inside.sum(),'invalid within',np.count_nonzero(inside&~valid),'out of county geometry rasterized center')
 print('valid-area proxy ha',valid[inside].sum()*900/10000,'county area sq km',p.area/1e6)
