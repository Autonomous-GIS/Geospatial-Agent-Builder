import os, fiona, json, math
from geographiclib.geodesic import Geodesic
p=os.path.join(os.environ['AGENT_DATA_DIR'],'H02_regional.gpkg')
with fiona.open(p,layer='H02_regional') as src:
 for ft in src:
  pr=dict(ft['properties'])
  if pr['huc12']=='020503061201':
   geom=ft['geometry']; print('properties', {k:pr[k] for k in ['huc12','name','areasqkm','areaacres','states','tohuc']}, 'geom_type',geom['type'])
   # Polygon or MultiPolygon rings, geodesic area via WGS84 ellipsoid
   polys=[geom['coordinates']] if geom['type']=='Polygon' else geom['coordinates']
   total=0
   for poly in polys:
    # exterior area subtract holes
    for i,ring in enumerate(poly):
     g=Geodesic.WGS84.Polygon()
     for lon,lat in ring: g.AddPoint(lat,lon)
     _,_,a=g.Compute(False,True)
     total += abs(a) if i==0 else -abs(a)
   print('geodesic_area_km2',total/1e6,'area_attribute_km2',pr['areasqkm'],'difference_pct',(total/1e6/pr['areasqkm']-1)*100)
   print('acre_conversion_km2',pr['areaacres']*0.0040468564224,'vs_area_attr',pr['areasqkm'])
