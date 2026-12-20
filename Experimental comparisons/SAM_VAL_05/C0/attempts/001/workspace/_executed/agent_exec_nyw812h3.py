import geopandas as gpd, os, numpy as np, rasterio
from collections import Counter
f=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
g=gpd.read_file(f)
p=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy()
print('tracts',len(p),'crs',p.crs,'geom types',p.geom_type.value_counts().to_dict())
with rasterio.open(os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_az.tif')) as r:
 p=p.to_crs(r.crs)
 from rasterio.windows import from_bounds
 b=p.total_bounds
 w=from_bounds(*b,transform=r.transform).round_offsets().round_lengths()
 print('bounds',b,'window',w)
 a=r.read(1,window=w)
 print(a.shape,Counter(a.ravel()).most_common())
 print('transform',r.window_transform(w))
import importlib.util
for x in ['libpysal','esda','scipy','shapely']:
 print(x, bool(importlib.util.find_spec(x)))