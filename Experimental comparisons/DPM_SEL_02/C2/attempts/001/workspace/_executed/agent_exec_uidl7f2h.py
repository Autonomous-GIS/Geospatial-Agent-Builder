import os, json, hashlib
from pathlib import Path
import pandas as pd
import geopandas as gpd
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
for name in ['tracts_wa.gpkg','acs_wa.csv']:
 p=root/name; print(name,hashlib.sha256(p.read_bytes()).hexdigest())
print('layers',gpd.list_layers(root/'tracts_wa.gpkg'))
gdf=gpd.read_file(root/'tracts_wa.gpkg', rows=3)
print('geom schema',gdf.dtypes.to_dict(),'crs',gdf.crs,'geom',gdf.geom_type.value_counts().to_dict())
print(gdf.drop(columns='geometry').head().to_dict('records'))
df=pd.read_csv(root/'acs_wa.csv',nrows=5,dtype=str)
print('csv columns',df.columns.tolist()); print(df.to_dict('records'))
print('csv size rows',sum(1 for _ in open(root/'acs_wa.csv'))-1)
