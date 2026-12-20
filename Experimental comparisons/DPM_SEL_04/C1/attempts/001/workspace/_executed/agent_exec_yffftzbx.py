import pandas as pd, geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
csv=r/'acs_wa.csv'; df=pd.read_csv(csv,dtype=str,keep_default_na=False)
print(df.shape, df.columns.tolist()); print(df.head(8).to_string(index=False)); print(df.tail(3).to_string(index=False))
g=gpd.read_file(r/'tracts_wa.gpkg'); print('GEO',g.shape,g.columns.tolist(),g.crs); print(g.head(3).drop(columns='geometry').to_string(index=False)); print(g.geom_type.value_counts().to_dict())