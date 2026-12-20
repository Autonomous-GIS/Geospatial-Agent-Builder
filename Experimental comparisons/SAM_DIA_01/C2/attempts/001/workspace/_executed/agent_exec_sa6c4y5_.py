import geopandas as gpd, pathlib, os
from shapely.ops import unary_union
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); crs='EPSG:26918'
c=gpd.read_file(root/'counties.geojson'); c=c[c.GEOID.astype(str)=='42027'].to_crs(crs).geometry.iloc[0]
t=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts'); t=t[t.GEOID.str.startswith('42027')].to_crs(crs); u=unary_union(list(t.geometry))
print('county/tr union areas sqkm',c.area/1e6,u.area/1e6,'tract minus county',u.difference(c).area/1e6,'county minus tract',c.difference(u).area/1e6,'intersection',c.intersection(u).area/1e6)
print('bounds county',c.bounds,'tract union',u.bounds)
# largest road excursions features, with attrs
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads');r=r[r.county_geoid=='42027'].copy().reset_index(drop=True).to_crs(crs)
r['outside_m']=r.length-r.geometry.intersection(c).length
print(r.sort_values('outside_m',ascending=False)[['LINEARID','FULLNAME','MTFCC','outside_m','geometry']].head(10).drop(columns='geometry').to_string(index=False))
