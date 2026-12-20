import geopandas as gpd, os, pandas as pd
base=os.environ['AGENT_DATA_DIR']
for fn in os.listdir(base):
 p=os.path.join(base,fn)
 print('\n',fn)
 if fn.endswith('.gpkg'):
  import fiona
  print('layers',fiona.listlayers(p))
  for lyr in fiona.listlayers(p):
   g=gpd.read_file(p,layer=lyr)
   print(lyr, 'n',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict(),'bounds',g.total_bounds)
   print('cols',list(g.columns))
   print(g.drop(columns='geometry').head(3).to_string(index=False))
 else:
  x=pd.read_csv(p)
  print(x.shape, x.dtypes.to_dict(), '\n',x.head(6).to_string(index=False), '\n',x.tail(3).to_string(index=False))