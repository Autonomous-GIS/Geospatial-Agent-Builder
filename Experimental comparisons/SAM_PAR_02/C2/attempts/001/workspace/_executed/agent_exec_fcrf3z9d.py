import pandas as pd, geopandas as gpd, json
from pathlib import Path
r=Path('/tmp/gis_run_3nd1jyz6/input')
df=pd.read_csv(r/'hospitals.csv')
print(df.shape,df.columns.tolist()); print(df.head(8).to_string(index=False)); print(df.dtypes.to_string());
g=gpd.read_file(r/'counties.geojson'); print('county',g.shape,g.crs,g.columns.tolist(),g.geom_type.value_counts().to_dict()); print(g.head().drop(columns='geometry').to_string(index=False))