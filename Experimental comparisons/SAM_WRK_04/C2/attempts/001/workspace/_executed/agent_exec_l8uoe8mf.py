import os
from pathlib import Path
import geopandas as gpd, numpy as np, rasterio
from rasterio.mask import mask
from rasterio.features import rasterize
from shapely.ops import unary_union
from shapely.geometry import box
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
county=gpd.read_file(D/'counties.geojson'); county=county[county.GEOID.astype(str)=='42027'].to_crs('EPSG:5070')
with rasterio.open(D/'landcover_pa.tif') as src:
 a, tr = mask(src, [county.geometry.iloc[0]], crop=True, filled=False)
 aff=tr; sh=a.shape[1:]
# Read all eligible roads by attribute filter
roads=gpd.read_file(D/'roads_pa.gpkg', where="MTFCC IN ('S1100','S1200')")
print('selected roads',len(roads),roads.MTFCC.value_counts().to_dict())
roads=roads.to_crs('EPSG:5070')
# Include any roads within 1000m of county (whether county-assigned or nearby)
boundary_area=county.geometry.iloc[0]
roads=roads[roads.geometry.intersects(boundary_area.buffer(1000))]
print('locally relevant features',len(roads),roads.MTFCC.value_counts().to_dict())
buffers=[g.buffer(1000) for g in roads.geometry if g is not None and not g.is_empty]
union=unary_union(buffers)
near=rasterize([(union,1)],out_shape=sh,transform=aff,fill=0,dtype='uint8',all_touched=False).astype(bool)
valid=~np.ma.getmaskarray(a[0]); classes=np.asarray(a[0].filled(0))
dev=np.isin(classes,[21,22,23,24])
for label,sel in [('within_1km',near&valid),('elsewhere',~near&valid)]:
 n=int(sel.sum()); d=int((dev&sel).sum()); print(label,n,d,d/n, 'km2',n*.0009,d*.0009)
near_s=(dev&(near&valid)).sum()/(near&valid).sum(); far_s=(dev&(~near&valid)).sum()/(~near&valid).sum()
print('diff pp',100*(near_s-far_s),'ratio',near_s/far_s,'all valid',valid.sum())
