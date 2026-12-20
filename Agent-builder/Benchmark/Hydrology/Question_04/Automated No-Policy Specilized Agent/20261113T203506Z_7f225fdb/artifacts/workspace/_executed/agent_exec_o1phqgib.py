import os,geopandas as gpd,rasterio,numpy as np
from rasterio.features import shapes
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE'];
a=gpd.read_file(os.path.join(D,'watershed_boundary_a.gpkg'));b=gpd.read_file(os.path.join(D,'watershed_boundary_b.gpkg'))
with rasterio.open(os.path.join(W,'dem_basin_screen.tif')) as r:
 m=r.read(1)==1; trans=r.transform; crs=r.crs
 polys=[shape(g) for g,v in shapes(m.astype('uint8'),mask=m,transform=trans) if v==1]
 from shapely.ops import unary_union
 basin=unary_union(polys)
print('raster mask cells',m.sum(),'polygon parts',len(polys),'basin geom area native',basin.area/1e6,'bounds',basin.bounds)
tr=Transformer.from_crs(26918,4326,always_xy=True).transform
 basin_ll=transform(tr,basin)
# For compare projected WBD - already EPSG4326
for label,g in [('A',a),('B',b)]:
 # target HUC12
 t=g[g.huc12=='020503061107'].geometry.iloc[0]
 tproj=transform(Transformer.from_crs(4326,26918,always_xy=True).transform,t)
 ix=basin.intersection(tproj).area; print(label,'target huc12 area km2',tproj.area/1e6,'dem overlap',ix/1e6,'fraction basin',ix/basin.area,'fraction target',ix/tproj.area,'Jaccard',ix/basin.union(tproj).area)
 # union of recursively upstream HUC12s including target
 tab=g[g.huc12.notna()][['huc12','tohuc','geometry']].copy(); target='020503061107';selected={target}; change=True
 while change:
  n=len(selected)
  for _,rr in tab.iterrows():
   if rr.tohuc in selected:selected.add(rr.huc12)
  change=len(selected)>n
 z=tab[tab.huc12.isin(selected)]
 up=unary_union([transform(Transformer.from_crs(4326,26918,always_xy=True).transform,q) for q in z.geometry])
 inter=basin.intersection(up).area
 print(label,'selected hucs',len(z),'union area',up.area/1e6,'overlap',inter/1e6,'basin fraction',inter/basin.area,'union fraction',inter/up.area,'jaccard',inter/basin.union(up).area)
 # output object-specific target polygon metadata
 print('target attrs',g[g.huc12=='020503061107'][['objectid','areasqkm','areaacres','loaddate']].to_dict('records'))
