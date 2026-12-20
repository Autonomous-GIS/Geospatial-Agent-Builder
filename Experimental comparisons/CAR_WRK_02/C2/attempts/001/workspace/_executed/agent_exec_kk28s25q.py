import pandas as pd, geopandas as gpd, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
f=root/'pm25_daily.csv'
print('csv header/sample:')
df=pd.read_csv(f,nrows=8)
print(df.to_string(index=False)); print('\ndtypes',df.dtypes.to_dict())
g=gpd.read_file(root/'counties.geojson')
print('\ngeo shape/crs',g.shape,g.crs,'cols',list(g.columns));print(g.head(3).drop(columns='geometry').to_string(index=False)); print('bounds',g.total_bounds)
