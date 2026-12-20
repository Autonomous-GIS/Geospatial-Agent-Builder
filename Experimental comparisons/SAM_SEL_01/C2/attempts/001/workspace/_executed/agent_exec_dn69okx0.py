import geopandas as gpd, pandas as pd, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(root/'tracts_wa.gpkg')
d=pd.read_csv(root/'acs_wa.csv')
print('geo',len(g),g.crs,g.columns.tolist())
print(g.head(2).drop(columns='geometry').to_string(index=False))
print('data',len(d),d.columns.tolist())
print(d.head(4).to_string(index=False))
print(d.dtypes.to_string())