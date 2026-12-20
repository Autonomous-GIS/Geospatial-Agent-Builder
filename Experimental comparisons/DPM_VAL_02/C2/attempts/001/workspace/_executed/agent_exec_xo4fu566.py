import os, pathlib, pandas as pd, json
base=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(base/'hospitals.csv', dtype=str)
print('hospitals shape',h.shape,'columns',h.columns.tolist()); print(h.head(5).to_string(index=False)); print('nulls',h.isna().sum().to_dict()); print('unique', {c:h[c].nunique(dropna=False) for c in h.columns})
import geopandas as gpd
c=gpd.read_file(base/'counties.geojson')
print('counties',c.shape,c.columns.tolist(), 'crs',c.crs, 'geom',c.geom_type.value_counts().to_dict())
print(c.head(3).to_string(index=False)); print('nulls',c.drop(columns=c.geometry.name).isna().sum().to_dict()); print('bounds',c.total_bounds); print('unique vals', {x:c[x].nunique(dropna=False) for x in c.columns if x!=c.geometry.name})