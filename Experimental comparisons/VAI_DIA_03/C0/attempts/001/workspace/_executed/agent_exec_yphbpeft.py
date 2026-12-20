import geopandas as gpd, os
root=os.environ['AGENT_DATA_DIR']
c=gpd.read_file(os.path.join(root,'counties.geojson'))
print(c[c.GEOID=='12086'][['GEOID','NAME','CENSUSAREA']].to_string(index=False))
t=gpd.read_file(os.path.join(root,'tracts_fl.gpkg'))
print(t[t.COUNTYFP=='086'].shape, t[t.COUNTYFP=='086'].STATEFP.unique(),t[t.COUNTYFP=='086'].GEOID.head().tolist())
