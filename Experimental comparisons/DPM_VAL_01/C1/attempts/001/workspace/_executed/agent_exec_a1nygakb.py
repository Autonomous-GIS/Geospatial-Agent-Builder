import os, pandas as pd, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(D/'acs_fl.csv',dtype='string')
print(a.shape); print(a.dtypes.to_string()); print(a.head(8).to_string()); print(a.tail(5).to_string())
g=gpd.read_file(D/'tracts_fl.gpkg')
print('gdf',g.shape,'crs',g.crs,'types',g.geom_type.value_counts().to_dict()); print(g.dtypes.to_string()); print(g.head(3).drop(columns='geometry').to_string()); print(g.columns.tolist())
