import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); g=gpd.read_file(p)
print(g[(g.NAME.str.lower()=='centre')][['GEOID','STATEFP','COUNTYFP','NAME','CENSUSAREA']].to_string(index=False))