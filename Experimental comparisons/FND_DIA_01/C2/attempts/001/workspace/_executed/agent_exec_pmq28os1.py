import os, pandas as pd, geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
f=p/'acs_fl.csv'
df=pd.read_csv(f,nrows=5,dtype=str)
print(df.columns.tolist()); print(df.to_string(index=False))
print('csv size rows',sum(1 for _ in open(f))-1)
g=p/'tracts_fl.gpkg'
print(gpd.list_layers(g))
