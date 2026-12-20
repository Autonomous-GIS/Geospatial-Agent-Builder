import os, geopandas as gpd, sqlite3, json, math
from geographiclib.geodesic import Geodesic
p=os.path.join(os.environ['AGENT_DATA_DIR'],'H02_regional.gpkg')
gdf=gpd.read_file(p)
r=gdf[gdf['huc12']=='020503061201']
print('rows',len(r),'columns',list(r.columns))
row=r.iloc[0]; geom=row.geometry
print('geometry',geom.geom_type,'valid',geom.is_valid,'empty',geom.is_empty,'bounds',geom.bounds,'parts',len(geom.geoms) if hasattr(geom,'geoms') else 1)
def ring_area(ring):
    poly=Geodesic.WGS84.Polygon()
    for x,y in ring.coords: poly.AddPoint(y,x)
    return abs(poly.Compute(False,True)[2])
def geodesic_poly_area(poly):
    a=ring_area(poly.exterior)
    for ring in poly.interiors: a-=ring_area(ring)
    return a
geom_area = sum(geodesic_poly_area(x) for x in geom.geoms) if geom.geom_type=='MultiPolygon' else geodesic_poly_area(geom)
print('geodesic_area_m2',geom_area,'km2',geom_area/1e6,'acres',geom_area/4046.8564224)
print('attribute',row['areasqkm'],row['areaacres'])
print('gap km2',geom_area/1e6-float(row['areasqkm']))
