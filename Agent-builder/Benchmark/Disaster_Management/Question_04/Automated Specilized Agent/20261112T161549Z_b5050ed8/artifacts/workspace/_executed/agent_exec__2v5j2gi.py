import os, json
from pathlib import Path
import pandas as pd
import geopandas as gpd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
for f in D.iterdir():
 print('\nFILE',f.name)
 if f.suffix=='.csv': print(pd.read_csv(f).to_string(index=False))
 else:
  import fiona
  print('layers',fiona.listlayers(f))
  for layer in fiona.listlayers(f):
   g=gpd.read_file(f,layer=layer)
   print('layer',layer,'rows',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict())
   print(g.dtypes.to_dict())
   print(g.head(3).drop(columns='geometry').to_string(index=False))