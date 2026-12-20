import os, pandas as pd, json, geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(p/fn)
 print('\n',fn, d.shape, d.dtypes.to_dict(), 'nulls',d.isna().sum().to_dict())
 print(d.head(4).to_string(index=False))
g=gpd.read_file(p/'counties.geojson')
print('\ngeo',g.shape,g.crs,g.columns.tolist(),g.geom_type.value_counts().to_dict())
print(g.head(3).to_string(index=False))
print('bounds',g.total_bounds)
