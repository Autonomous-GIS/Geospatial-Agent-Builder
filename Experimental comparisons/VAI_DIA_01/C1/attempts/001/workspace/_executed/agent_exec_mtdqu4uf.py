import os, geopandas as gpd
q=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); g=gpd.read_file(q)
print(g[(g.STATEFP=='53')].NAME.unique()[:]); print(g[(g.STATEFP=='53')&(g.NAME.str.contains('King'))][['GEOID','NAME']].to_string(index=False))