import os,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(D+'/roads_pa.gpkg',layer='roads'); c=gpd.read_file(D+'/counties.geojson')
print(c[c.NAME.str.contains('Centre',case=False)][['GEOID','NAME','STATEFP','COUNTYFP']].to_string(index=False))
print(r.county_geoid.value_counts(dropna=False).head(12).to_string())
print(r.MTFCC.value_counts().head(15).to_string());print('null/empty',r.geometry.isna().sum(),r.geometry.is_empty.sum(),'invalid',(~r.geometry.is_valid).sum(),'types',r.geom_type.value_counts().to_dict())