import pandas as pd, geopandas as gpd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(p/'acs_wa.csv', nrows=5)
print(df.columns.tolist()); print(df.to_string(index=False))
g=gpd.read_file(p/'tracts_wa.gpkg', rows=5)
print(g.columns.tolist()); print(g.crs); print(g.drop(columns='geometry').to_string(index=False))