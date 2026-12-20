import geopandas as gpd, os, fiona
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_az.gpkg');
d=gpd.read_file(p,where="county_geoid IN ('04013','04005')"); print(len(d),d.crs,d.county_geoid.value_counts().to_dict(),d.total_bounds)
c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')); print(c[c.GEOID.isin(['04013','04005'])][['GEOID','NAME','CENSUSAREA']].to_string(index=False))
