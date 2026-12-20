import geopandas as gpd, os
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg'); k=r[(r.county_geoid=='53033') & r.FULLNAME.eq('6th Ave S')]
c=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/counties.geojson'); cp=c[c.GEOID=='53033']
print('county',cp[['GEOID','NAME']].to_dict('records'),cp.total_bounds)
for _,x in k.head(6).iterrows(): print(x.LINEARID,x.geometry.bounds,x.geometry.representative_point().coords[:])
# points in county representative coordinates
print(cp.geometry.iloc[0].representative_point().coords[:])