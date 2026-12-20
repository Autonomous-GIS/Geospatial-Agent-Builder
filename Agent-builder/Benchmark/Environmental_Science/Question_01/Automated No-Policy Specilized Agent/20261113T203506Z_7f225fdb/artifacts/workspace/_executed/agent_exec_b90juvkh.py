import os, pandas as pd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 print('\n###',f)
 if f.endswith('.csv'):
  df=pd.read_csv(p)
  print(df.shape, list(df.columns))
  print(df.head(8).to_string(index=False))
 else:
  try:
   import geopandas as gpd
   g=gpd.read_file(p)
   print(g.shape, g.crs, list(g.columns))
   print(g.head(8).to_string(index=False))
  except Exception as e: print(type(e).__name__,e)