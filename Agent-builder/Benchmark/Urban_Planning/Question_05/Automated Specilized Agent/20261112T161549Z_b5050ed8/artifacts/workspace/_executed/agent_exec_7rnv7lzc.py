import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 print('\n',f)
 if f.endswith('.csv'):
  df=pd.read_csv(p); print(df.shape); print(df.head(15).to_string(index=False)); print(df.dtypes.to_string())
 elif f.endswith('.gpkg'):
  import fiona
  print(fiona.listlayers(p))
  for layer in fiona.listlayers(p):
   x=gpd.read_file(p,layer=layer); print(layer,x.shape,x.crs, list(x.columns)); print(x.drop(columns='geometry').head(3).to_string(index=False))