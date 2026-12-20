import os, geopandas as gpd, pandas as pd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
gp=root/'tracts_az.gpkg'
print('layers',gpd.list_layers(gp))
df=pd.read_csv(root/'acs_az.csv', nrows=5)
print('CSV cols',df.columns.tolist()); print(df.to_string(index=False))
print('dtypes',df.dtypes.astype(str).to_dict())
g=gpd.read_file(gp, rows=3)
print('GPKG schema columns',g.columns.tolist()); print(g.dtypes.astype(str).to_dict()); print('crs',g.crs,'geom types',g.geom_type.tolist()); print(g.drop(columns='geometry').to_string(index=False))