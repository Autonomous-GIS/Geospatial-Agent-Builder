import os, json
from pathlib import Path
import pandas as pd
import geopandas as gpd
base=Path(os.environ['AGENT_DATA_DIR'])
for f in ['epa_2024_interpolation_methods.csv','epa_pm25_2024_panjny_candidate_rows.csv']:
 d=pd.read_csv(base/f)
 print('\n',f,d.shape, list(d.columns))
 print(d.head(4).to_string(index=False))
for f in ['pm25_2024_eligible_monitors.gpkg','pm25_screen_grid.gpkg']:
 p=base/f
 print('\n',f, gpd.list_layers(p))
 for layer in gpd.list_layers(p).name:
  d=gpd.read_file(p,layer=layer)
  print('layer',layer,'shape',d.shape,'crs',d.crs,'geom',d.geom_type.value_counts().to_dict())
  print(d.drop(columns='geometry').head(5).to_string(index=False))