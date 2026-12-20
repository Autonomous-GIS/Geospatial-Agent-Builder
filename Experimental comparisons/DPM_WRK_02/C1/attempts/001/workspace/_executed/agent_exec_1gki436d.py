import geopandas as gpd,os
b=os.environ['AGENT_DATA_DIR'];w=os.environ['AGENT_WORKSPACE']
t=gpd.read_file(os.path.join(b,'tracts_az.gpkg'),layer='tracts');print(t.GEOID.dtype,repr(t[t.GEOID.str.startswith('04013')].sort_values('GEOID').GEOID.iloc[0]),repr(t[t.GEOID.str.startswith('04013')].sort_values('GEOID').GEOID.iloc[0])[:])
o=gpd.read_file(os.path.join(w,'maricopa_roads_by_tract.gpkg'),layer='roads_by_tract');print(o.tract_geoid.dtype,repr(o.tract_geoid.iloc[0]),o.tract_geoid.head().tolist())