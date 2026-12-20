import os,geopandas as gpd,rasterio,numpy as np
from rasterio.features import shapes
from shapely.geometry import shape
from shapely.ops import transform,unary_union
from pyproj import Transformer
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE'];a=gpd.read_file(os.path.join(D,'watershed_boundary_a.gpkg'));b=gpd.read_file(os.path.join(D,'watershed_boundary_b.gpkg'))
with rasterio.open(os.path.join(W,'dem_basin_screen.tif')) as r:
 m=r.read(1)==1; polys=[shape(geom) for geom,val in shapes(m.astype('uint8'),mask=m,transform=r.transform) if val==1]; basin=unary_union(polys)
print('raster mask cells',int(m.sum()),'polygon parts',len(polys),'basin geom area km2',basin.area/1e6,'bounds',basin.bounds)
proj=Transformer.from_crs(4326,26918,always_xy=True).transform
for label,g in [('A',a),('B',b)]:
 t=g[g.huc12=='020503061107'].geometry.iloc[0]; tproj=transform(proj,t); ix=basin.intersection(tproj).area
 print(label,'target HUC12 area km2',tproj.area/1e6,'DEM overlap km2',ix/1e6,'fraction basin',ix/basin.area,'fraction target',ix/tproj.area,'Jaccard',ix/basin.union(tproj).area)
 tab=g[g.huc12.notna()][['huc12','tohuc','geometry']].copy();target='020503061107';selected={target};change=True
 while change:
  n=len(selected)
  for _,rr in tab.iterrows():
   if rr.tohuc in selected:selected.add(rr.huc12)
  change=len(selected)>n
 z=tab[tab.huc12.isin(selected)];up=unary_union([transform(proj,q) for q in z.geometry]); inter=basin.intersection(up).area
 print(label,'upstream-linked HUC12 count',len(z),'union area km2',up.area/1e6,'overlap km2',inter/1e6,'basin fraction',inter/basin.area,'union fraction',inter/up.area,'jaccard',inter/basin.union(up).area)
 print('target attrs',g[g.huc12=='020503061107'][['objectid','areasqkm','areaacres','loaddate']].to_dict('records'))