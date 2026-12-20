import pandas as pd, os, json, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);
for f in D.iterdir():
 print('\nFILE',f.name)
 if f.suffix=='.csv':
  df=pd.read_csv(f,nrows=6); print(df.columns.tolist()); print(df.to_string(index=False))
 elif f.suffix=='.gpkg':
  print(gpd.list_layers(f))
  g=gpd.read_file(f); print(g.shape,g.columns.tolist(),g.crs); print(g.head(3).drop(columns='geometry').to_string(index=False))
