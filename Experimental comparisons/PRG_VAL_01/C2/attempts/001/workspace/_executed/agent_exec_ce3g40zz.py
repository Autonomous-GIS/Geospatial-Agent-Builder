import os,pathlib, json, importlib.metadata as md
import pandas as pd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
print('versions', {x:(md.version(x) if md.packages_distributions().get(x) else 'NA') for x in ['geopandas','shapely','pyogrio','fiona','pandas']})
print(pd.read_csv(root/'acs_pa.csv', nrows=5).to_string())
print('csv columns')
df=pd.read_csv(root/'acs_pa.csv', nrows=0); print(df.columns.tolist()); print(df.dtypes.to_dict())
import geopandas as gpd
p=root/'tracts_pa.gpkg'
print('layers',gpd.list_layers(p).to_dict('records'))
g=gpd.read_file(p,rows=5)
print(g.to_string()); print('crs',g.crs, 'columns',g.columns.tolist(), 'dtypes',g.dtypes.astype(str).to_dict())