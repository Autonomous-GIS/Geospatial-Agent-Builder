import os, pandas as pd, geopandas as gpd, pathlib
b=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['hospitals.csv','acs_pa.csv']:
 d=pd.read_csv(b/fn); print('\n',fn,d.shape,list(d.columns)); print(d.head(3).to_string(index=False))
for fn in ['counties.geojson','tracts_pa.gpkg']:
 g=gpd.read_file(b/fn); print('\n',fn,g.shape,g.crs,list(g.columns)); print(g.head(2).drop(columns='geometry').to_string(index=False)); print('geom',g.geom_type.value_counts().to_dict())
