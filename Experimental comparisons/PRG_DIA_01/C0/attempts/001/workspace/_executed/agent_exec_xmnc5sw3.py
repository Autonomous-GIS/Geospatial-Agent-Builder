import geopandas as gpd, os
c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
print(c[c.GEOID=='04013'][['GEOID','NAME','STATEFP','COUNTYFP','CENSUSAREA']].to_string(index=False)); print(c[c.GEOID=='04013'].geometry.iloc[0].geom_type,c.total_bounds)