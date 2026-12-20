import os, fiona
from shapely.geometry import shape
from shapely.ops import transform, unary_union
from pyproj import Transformer
root=os.environ['AGENT_DATA_DIR']
with fiona.open(os.path.join(root,'counties.geojson')) as s:
 fc=[f for f in s if f['properties'].get('GEOID')=='42027'][0]
with fiona.open(os.path.join(root,'tracts_pa.gpkg'),layer='tracts') as s:
 ft=[f for f in s if f['properties'].get('STATEFP')=='42' and f['properties'].get('COUNTYFP')=='027']
t=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True).transform
cg=transform(t,shape(fc['geometry']))
tgs=[transform(t,shape(f['geometry'])) for f in ft]
tu=unary_union(tgs)
print('areas km2 county/tractunion/intersection/symdiff',cg.area/1e6,tu.area/1e6,cg.intersection(tu).area/1e6,cg.symmetric_difference(tu).area/1e6)
print('bounds',cg.bounds,tu.bounds,'n tract polygons',len(tgs),'component union type',tu.geom_type)
print('diffs county minus tract',cg.difference(tu).area/1e6,'tract minus county',tu.difference(cg).area/1e6)
print('tract geoid sample min/max geom bounds')