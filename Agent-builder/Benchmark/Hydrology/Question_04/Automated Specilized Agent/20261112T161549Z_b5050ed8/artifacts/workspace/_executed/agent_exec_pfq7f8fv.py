import os,rasterio,numpy as np,geopandas as gpd
from rasterio.features import shapes
from shapely.geometry import shape
from shapely.ops import unary_union
ws=os.environ['AGENT_WORKSPACE'];base=os.environ['AGENT_DATA_DIR']
with rasterio.open(ws+'/dem_basin_snap.tif') as d:
 arr=d.read(1); geoms=[shape(g) for g,v in shapes(arr.astype('uint8'),mask=arr==1,transform=d.transform) if v==1]
 poly=unary_union(geoms);bas=gpd.GeoDataFrame(geometry=[poly],crs=d.crs)
 area=poly.area/1e6; print('valid snap basin area km2',area,'parts',len(geoms),'bounds',poly.bounds)
 out=gpd.read_file(base+'/conestoga_outlet.gpkg').to_crs(d.crs).geometry.iloc[0]; print('point-dist from snap cell',out.distance(poly), 'inside polygon',poly.covers(out))
 for fn in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
  x=gpd.read_file(base+'/'+fn).to_crs(d.crs)
  print('\n',fn)
  for oid in [297,20338]:
   r=x[x.objectid==oid].iloc[0]; g=r.geometry; inter=poly.intersection(g).area/1e6
   print(oid,r['name'],'geom area',g.area/1e6,'inter',inter,'basin contained fraction',inter/area,'reference contained fraction',inter/(g.area/1e6),'IoU',inter/(poly.union(g).area/1e6))
  # intersect all layer6 and summarize region of basin per unit
  vals=[]
  for _,r in x[x.source_layer==6].iterrows():
   inter=poly.intersection(r.geometry).area/1e6
   if inter>0.5: vals.append((r.objectid,r['name'],r.areasqkm,r.areaacres,inter,inter/area))
  print('HUC lower polygons intersect >0.5 km²',len(vals),'sum inter km2',sum(t[4] for t in vals))
  print(sorted(vals,key=lambda z:-z[4])[:20])
# Keep DEM candidate polygon as gpkg
bas.to_file(ws+'/dem_sfd_snapped_screening.gpkg',driver='GPKG')
