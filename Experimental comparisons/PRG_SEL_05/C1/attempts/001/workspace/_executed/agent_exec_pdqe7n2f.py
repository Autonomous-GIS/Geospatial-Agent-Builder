import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['tracts_wa.gpkg','roads_wa.gpkg']:
 p=os.path.join(D,f)
 print('\n',f, gpd.list_layers(p))
 for lyr in gpd.list_layers(p).name:
  x=gpd.read_file(p,layer=lyr,rows=3)
  print(lyr, 'crs=',x.crs,'cols=',list(x.columns),'types=',x.geom_type.value_counts().to_dict())
  print(x.drop(columns='geometry').head(2).to_string(index=False))
