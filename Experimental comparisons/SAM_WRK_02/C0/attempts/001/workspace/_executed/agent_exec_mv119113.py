import os,json,math
from pathlib import Path
import rasterio
from rasterio.windows import from_bounds,Window
from shapely.geometry import shape,mapping
root=Path(os.environ['AGENT_DATA_DIR']); f=next(x for x in json.load(open(root/'counties.geojson'))['features'] if x['properties'].get('GEOID')=='53033')
with rasterio.open(root/'landcover_wa.tif') as ds:
 g=rasterio.warp.transform_geom('EPSG:4326',ds.crs,mapping(shape(f['geometry'])))
 w=from_bounds(*shape(g).bounds,transform=ds.transform)
 r0=max(0,math.floor(w.row_off));c0=max(0,math.floor(w.col_off));r1=min(ds.height,math.ceil(w.row_off+w.height));c1=min(ds.width,math.ceil(w.col_off+w.width))
 core=Window(c0,r0,c1-c0,r1-r0)
 ext=Window(max(0,c0-1),max(0,r0-1),min(ds.width,c1+1)-max(0,c0-1),min(ds.height,r1+1)-max(0,r0-1))
 print(w,core,ext, 'dims',core.height,core.width,ext.height,ext.width,'offsets',r0-int(ext.row_off),c0-int(ext.col_off))