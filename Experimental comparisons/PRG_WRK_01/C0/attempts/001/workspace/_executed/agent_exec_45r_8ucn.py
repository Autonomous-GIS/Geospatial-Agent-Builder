import os,geopandas as gpd
D=os.environ['AGENT_DATA_DIR'];
counties=gpd.read_file(os.path.join(D,'counties.geojson'))
tracts=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
print(counties.shape,counties.crs,counties.columns.tolist()); print(counties[counties.STATEFP=='12'].shape); print(counties[counties.STATEFP=='12'][['GEOID','NAME','STATEFP','COUNTYFP']].head().to_string(index=False));
print(tracts.shape,tracts.crs,tracts.columns.tolist()); print(tracts.head().drop(columns='geometry').to_string()); print('tract GEOID type',tracts.GEOID.dtype)