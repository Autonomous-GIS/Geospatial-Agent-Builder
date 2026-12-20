import os, pandas as pd, geopandas as gpd, importlib.util
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
csv=pd.read_csv(p/'acs_tx.csv', nrows=5)
print(csv.to_string(index=False)); print('cols',list(csv.columns))
print('geo libs', {x: bool(importlib.util.find_spec(x)) for x in ['geopandas','libpysal','esda','scipy','statsmodels','sklearn']})
g=gpd.read_file(p/'tracts_tx.gpkg', rows=5)
print(g.crs, g.columns.tolist(), g.dtypes.astype(str).to_dict(),len(g)); print(g.drop(columns='geometry').to_string(index=False))