import os, geopandas as gpd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); c=gpd.read_file(p)
print(c[['GEOID','STATEFP','COUNTYFP','NAME','LSAD','CENSUSAREA']].query("NAME=='Centre' or STATEFP=='42'").to_string(index=False))
print(c[c.NAME.eq('Centre')][['GEOID','STATEFP','NAME']].to_dict('records'))
