import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_az.gpkg')
a=gpd.read_file(p, rows=5); print(a.to_string(index=False)); print(a.dtypes)
# county target
c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
print(c[c.GEOID=='04013'][['NAME','GEOID','STATEFP','COUNTYFP','CENSUSAREA']].to_string(index=False))