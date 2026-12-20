import geopandas as gpd, pandas as pd, fiona, os, collections, importlib.util
p=os.environ['AGENT_DATA_DIR']
tract=gpd.read_file(os.path.join(p,'tracts_az.gpkg'))
roads=gpd.read_file(os.path.join(p,'roads_az.gpkg'))
print('libs', {x: bool(importlib.util.find_spec(x)) for x in ['pyogrio','shapely','pyproj']})
print('tract counts',tract.groupby(['STATEFP','COUNTYFP']).size().sort_values(ascending=False).head(10).to_dict())
print('roads counties',roads.county_geoid.value_counts().head(15).to_dict())
print('road types',roads.RTTYP.value_counts(dropna=False).to_dict())
print('mtfcc',roads.MTFCC.value_counts(dropna=False).head(30).to_dict())
print('road extent', roads.total_bounds)
print('maricopa tract extent', tract[(tract.STATEFP=='04')&(tract.COUNTYFP=='013')].total_bounds)
