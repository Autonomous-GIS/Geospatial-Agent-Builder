import os, pathlib, pandas as pd, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','acs_tx.csv','county_population.csv']:
 d=pd.read_csv(p/f,nrows=5)
 print('\n',f, d.shape, list(d.columns)); print(d.to_string(index=False)[:2000])
import geopandas as gpd
for f in ['tracts_tx.gpkg','counties.geojson']:
 try:
  x=gpd.read_file(p/f, rows=3)
  print('\n',f, x.crs, len(x), list(x.columns)); print(x.drop(columns='geometry').to_string(index=False)[:1500]); print(x.geometry.geom_type.value_counts().to_dict())
 except Exception as e: print(type(e).__name__,e)
