import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); g=gpd.read_file(p)
r=g[g.NAME.str.casefold().eq('centre')]
print('matches',len(r),'records',r[['GEOID','STATEFP','COUNTYFP','NAME','CENSUSAREA']].to_dict('records'))
print('geom',r.geometry.iloc[0].geom_type, r.total_bounds, 'area',r.geometry.iloc[0].area)
