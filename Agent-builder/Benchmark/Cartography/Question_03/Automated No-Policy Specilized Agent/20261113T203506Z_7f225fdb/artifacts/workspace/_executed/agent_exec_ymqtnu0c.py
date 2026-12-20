import geopandas as gpd, os
from pyproj import Geod
b=os.environ['AGENT_DATA_DIR']; p=gpd.read_file(os.path.join(b,'nta_population_brooklyn.gpkg')); k=gpd.read_file(os.path.join(b,'park_property_area_nta.gpkg')); g=Geod(ellps='WGS84')
def area(x): return abs(g.geometry_area_perimeter(x)[0])
for name, x in [('pop',p),('park',k[k.boroname=='Brooklyn'])]:
 print(name, 'geod area total km2',sum(area(z) for z in x.geometry)/1e6)
 if name=='park':
  print('weighted coverage',x.park_property_m2.sum()/sum(area(z) for z in x.geometry), 'fraction source sum weighted')
  xx=x.copy(); xx['geodm2']=xx.geometry.map(area); print('fraction check max diff',(xx.park_property_m2/xx.geodm2-xx.park_property_fraction).abs().max())
  print('fraction weighted by supplied', (xx.park_property_fraction*xx.geodm2).sum()/xx.geodm2.sum())
print('NTA areas via geod & fraction check')
