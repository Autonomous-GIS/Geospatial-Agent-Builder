import os, pandas as pd, geopandas as gpd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
pd.set_option('display.max_columns',None)
df=pd.read_csv(r/'county_population.csv'); print(df.shape,df.dtypes); print(df.head()); print(df.tail())
g=gpd.read_file(r/'counties.geojson'); print('geo',g.shape,g.crs, g.columns.tolist(), g.geom_type.value_counts().to_dict()); print(g.head().drop(columns='geometry').to_string()); print('valid',g.geometry.is_valid.sum(), 'bounds',g.total_bounds)
