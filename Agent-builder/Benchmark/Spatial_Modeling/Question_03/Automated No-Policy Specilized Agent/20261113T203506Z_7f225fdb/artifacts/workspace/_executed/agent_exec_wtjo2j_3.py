import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f)
 print('\n',f, gpd.io.file.fiona.listlayers(p))
 for lyr in gpd.io.file.fiona.listlayers(p):
  g=gpd.read_file(p,layer=lyr)
  print('layer',lyr,'shape',g.shape,'crs',g.crs,'geom',g.geom_type.value_counts().to_dict())
  print(g.dtypes.to_dict())
  print(g.head(3).to_string())