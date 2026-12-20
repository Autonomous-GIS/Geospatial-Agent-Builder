import geopandas as gpd,os
c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
print(c[c.NAME.str.lower()=='centre'][['GEOID','STATEFP','COUNTYFP','NAME']].to_string(index=False))
print(c.head(3).to_string(index=False))
