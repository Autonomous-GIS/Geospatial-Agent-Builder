import os, fiona, geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
for fn in os.listdir(base):
 p=os.path.join(base,fn)
 print('\n',fn, fiona.listlayers(p))
 for lyr in fiona.listlayers(p):
  x=gpd.read_file(p,layer=lyr)
  print('layer',lyr,'n',len(x),'crs',x.crs,'cols',list(x.columns))
  print(x.drop(columns='geometry').head(8).to_string(index=False))