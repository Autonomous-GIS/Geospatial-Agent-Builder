import os,geopandas as gpd
for f in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 x=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/'+f)
 print('\n',f)
 print(x.loc[x.source_layer==6,['objectid','name','areaacres','areasqkm','loaddate']].sort_values('name').to_string(index=False))