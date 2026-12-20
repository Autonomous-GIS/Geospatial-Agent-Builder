import geopandas as gpd, fiona, os, numpy as np
from shapely.geometry import shape
roads=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg');
with fiona.open(os.environ['AGENT_DATA_DIR']+'/counties.geojson') as s: b=shape(next(f['geometry'] for f in s if f['properties']['GEOID']=='53033'))
bm=gpd.GeoSeries([b],crs=4326).to_crs(32610).iloc[0]; rm=roads.to_crs(32610)
ix=rm.sindex.query(bm,predicate='intersects'); hit=rm.iloc[ix]; print('all intersecting',len(hit),hit.county_geoid.value_counts().head(20).to_dict())
nonhit=hit[hit.county_geoid!='53033']; print('non target intersect rows',len(nonhit),'county',nonhit.county_geoid.value_counts().to_dict())
# sum length within target boundary all county geoid
print('intersection in boundary length by attribution km')
print(nonhit.assign(il=nonhit.geometry.intersection(bm).length/1000).groupby('county_geoid').agg(n=('LINEARID','size'), km=('il','sum')).sort_values('n',ascending=False).head(15).to_string())
# King-assigned outside parts stats from earlier and records cross by boundary
