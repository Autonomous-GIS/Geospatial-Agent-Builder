import os,pathlib,json,numpy as np
import rasterio
from rasterio.warp import transform_geom
from rasterio.windows import from_bounds
from shapely.geometry import shape, box
from shapely.ops import transform as shp_transform
from pyproj import Transformer
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
gj=json.load(open(root/'counties.geojson'))
feat=next(f for f in gj['features'] if f['properties'].get('GEOID')=='12086')
geom=shape(feat['geometry']); print('county',feat['properties'],'valid',geom.is_valid,'bounds CRS84',geom.bounds,'area deg',geom.area)
trans=Transformer.from_crs('OGC:CRS84','EPSG:5070',always_xy=True)
g5070=shp_transform(trans.transform,geom)
print('5070 bounds',g5070.bounds,'area km2',g5070.area/1e6)
with rasterio.open(root/'landcover_fl.tif') as lc, rasterio.open(root/'elevation_fl.tif') as el:
 print('landcover overlap',box(*lc.bounds).intersection(g5070).area/g5070.area)
 print('elev extent transformed approx')
 # window snap to source grid, clamp extent
 w=from_bounds(*g5070.bounds,transform=lc.transform)
 c0=max(0,int(np.floor(w.col_off))); r0=max(0,int(np.floor(w.row_off)))
 c1=min(lc.width,int(np.ceil(w.col_off+w.width))); r1=min(lc.height,int(np.ceil(w.row_off+w.height)))
 print('raw window',w,'window ints',c0,r0,c1,r1,'shape',r1-r0,c1-c0)
 win=rasterio.windows.Window(c0,r0,c1-c0,r1-r0)
 a=lc.read(1,window=win,masked=True)
 print('lc window',a.shape,'valid',a.count(),'unique/count',list(zip(*[x.tolist() for x in np.unique(a.compressed(),return_counts=True)]))[:100])
 # elevation window rough geographic bbox after projection
 print('lc grid transform',lc.window_transform(win))
 print('elev valid sample stats',el.nodata,el.read(1,window=rasterio.windows.Window(18000,18000,100,100),masked=True).compressed()[:5])
