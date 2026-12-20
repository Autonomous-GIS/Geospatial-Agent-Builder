import os,json
from pathlib import Path
from shapely.geometry import shape
from shapely.ops import transform as st
from pyproj import Transformer
root=Path(os.environ['AGENT_DATA_DIR']);d=json.load(open(root/'counties.geojson')); g=shape(next(f['geometry'] for f in d['features'] if f['properties'].get('GEOID')=='42027'))
for crs in ['EPSG:4269','EPSG:5070']:
 t=Transformer.from_crs('OGC:CRS84',crs,always_xy=True)
 print(crs,t.transform(-78.0,41.0), t.description)
 gg=st(t.transform,g);print(gg.bounds)
