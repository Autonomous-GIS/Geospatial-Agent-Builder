import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(os.path.join(base,'tracts_az.gpkg'),layer='tracts')
r=gpd.read_file(os.path.join(base,'roads_az.gpkg'),layer='roads', rows=5)
print('tract counts counties', t.groupby(['STATEFP','COUNTYFP']).size().sort_values(ascending=False).head(10))
print('tract Maricopa',t[t.GEOID.str.startswith('04013')].shape)
print(t[t.GEOID.str.startswith('04013')][['GEOID','NAME','NAMELSAD']].head())
print(r.to_string(index=False))