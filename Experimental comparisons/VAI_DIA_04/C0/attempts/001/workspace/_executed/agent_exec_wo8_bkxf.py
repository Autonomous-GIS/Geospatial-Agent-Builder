import geopandas as gpd, json,os,pyproj
root=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(os.path.join(root,'roads_pa.gpkg'),where="county_geoid = '42027'")
co=gpd.read_file(os.path.join(root,'counties.geojson')); print(co.crs)
ct=co[co.GEOID=='42027']; print(ct.crs,ct.total_bounds)
for crs in ['EPSG:4326','EPSG:26918','EPSG:321 Pennsylvania South','EPSG:5070']:
 try:
  m=roads.to_crs(crs).geometry.length.sum()/1000
  print(crs, m)
 except Exception as e: print(e)
print('bounds roads',roads.total_bounds)
print('null',roads.geometry.isna().sum(),roads.geometry.is_empty.sum(),roads.geometry.geom_type.value_counts().to_dict())