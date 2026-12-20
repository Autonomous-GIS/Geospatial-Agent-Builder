import os, pandas as pd, geopandas as gpd, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
print(pd.read_csv(p/'hospitals.csv', nrows=5).to_string())
print('hospital columns',pd.read_csv(p/'hospitals.csv',nrows=0).columns.tolist())
g=gpd.read_file(p/'tracts_pa.gpkg')
print('tracts',len(g),g.crs,g.columns.tolist(),g.geometry.geom_type.value_counts().to_dict())
print(g.head(2).drop(columns='geometry').to_string())
c=gpd.read_file(p/'counties.geojson')
print('counties',len(c),c.crs,c.columns.tolist())
print(c.head(2).drop(columns='geometry').to_string())
