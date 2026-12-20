import os, fiona, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for fn in ['pm25_2024_eligible_monitors.gpkg','pm25_unsampled_locations.gpkg']:
 p=os.path.join(D,fn)
 print('\n',fn, fiona.listlayers(p))
 for l in fiona.listlayers(p):
  g=gpd.read_file(p,layer=l)
  print('layer',l,'rows',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict())
  print(g.dtypes.to_dict())
  print(g.head(10).to_string(index=False))