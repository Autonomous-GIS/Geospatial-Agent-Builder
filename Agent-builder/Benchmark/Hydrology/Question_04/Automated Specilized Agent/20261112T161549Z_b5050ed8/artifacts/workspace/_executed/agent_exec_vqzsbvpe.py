import os,rasterio,numpy as np,geopandas as gpd
from rasterio.features import shapes
from shapely.geometry import shape
from shapely.ops import unary_union
ws=os.environ['AGENT_WORKSPACE']; base=os.environ['AGENT_DATA_DIR'];
with rasterio.open(ws+'/dem_basin_snap.tif') as d:
 x=d.read(1); basin=unary_union([shape(g) for g,v in shapes(x,mask=x==1,transform=d.transform) if v==1]); crs=d.crs
for fn in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 g=gpd.read_file(base+'/'+fn).to_crs(crs)
 vals=[]
 for _,r in g[g.source_layer==6].iterrows():
  a=r.geometry.area; ix=basin.intersection(r.geometry).area
  if ix>0.1e6: vals.append((r.objectid,r['name'],a/1e6,ix/1e6,ix/a))
 print('\n',fn)
 for z in sorted(vals,key=lambda z:-z[4]): print(z)
