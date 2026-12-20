import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
for fn in ['pm25_2024_eligible_monitors.gpkg','pm25_screen_grid.gpkg']:
 p=os.path.join(base,fn)
 print('\n',fn)
 print(gpd.list_layers(p))
 g=gpd.read_file(p)
 print(g.shape,g.crs, g.geom_type.value_counts().to_dict())
 print(g.columns.tolist())
 print(g.head(3).to_string())
 print('bounds',g.total_bounds)
