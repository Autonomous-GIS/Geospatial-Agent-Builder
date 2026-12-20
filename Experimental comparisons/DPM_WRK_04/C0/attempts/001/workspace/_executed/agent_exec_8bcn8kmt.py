import geopandas as gpd
v='/tmp/gis_run_8ujr4vb3/input/counties.geojson'; g=gpd.read_file(v)
print(g[g.NAME.str.contains('Centre',case=False,na=False)][['GEOID','STATEFP','COUNTYFP','NAME','CENSUSAREA']].to_string(index=False))
