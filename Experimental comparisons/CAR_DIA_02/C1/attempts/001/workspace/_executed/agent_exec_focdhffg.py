import geopandas as gpd, os, numpy as np
from shapely.ops import unary_union
p=os.environ['AGENT_DATA_DIR'];t=gpd.read_file(os.path.join(p,'tracts_az.gpkg'));t=t[(t.STATEFP=='04')&(t.COUNTYFP=='005')].to_crs('EPSG:26912')
u=unary_union(t.geometry.values)
print('sum area vs union',t.geometry.area.sum()/1e6,u.area/1e6,(t.geometry.area.sum()-u.area)/1e6)
# county road geometry union length and count duplicates
r=gpd.read_file(os.path.join(p,'roads_az.gpkg'));r=r[r.county_geoid=='04005'].to_crs('EPSG:26912')
print('sum length',r.length.sum()/1000,'union length',unary_union(r.geometry.values).length/1000,'duplicate line km', (r.length.sum()-unary_union(r.geometry.values).length)/1000)
# road line length portions outside county union
print('raw outside county length sum',sum(g.difference(u).length for g in r.geometry)/1000)
# area overlaps count based exact intersection maybe sjoin tract geometry pairs 
