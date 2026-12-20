import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']; county=gpd.read_file(os.path.join(D,'counties.geojson')); county=county[county.GEOID=='42027']
roads=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),bbox=tuple(county.total_bounds))
print(roads.MTFCC.value_counts(dropna=False).to_string());print('countycodes',roads.county_geoid.value_counts().head().to_dict())
