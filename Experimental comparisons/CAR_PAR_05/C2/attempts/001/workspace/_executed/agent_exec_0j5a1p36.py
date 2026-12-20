import geopandas as gpd, pandas as pd, os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(b/'tracts_wa.gpkg')
a=pd.read_csv(b/'acs_wa.csv')
print(g.shape, g.crs, g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string(index=False)); print(a.shape,a.columns.tolist()); print(a.head(5).to_string(index=False)); print(a.dtypes.to_string())