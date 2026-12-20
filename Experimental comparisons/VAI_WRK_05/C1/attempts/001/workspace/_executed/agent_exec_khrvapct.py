import geopandas as gpd, pandas as pd, pathlib, os, json
r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['tracts_wa.gpkg','roads_wa.gpkg']:
 x=gpd.read_file(r/f, rows=3); print('\n',f,x.crs,x.columns.tolist(),x.dtypes.astype(str).to_dict()); print(x.drop(columns='geometry').head().to_string(index=False))
for f in ['counties.geojson']:
 x=gpd.read_file(r/f); print('\n',f,x.crs,x.columns.tolist()); print(x.drop(columns='geometry').head())
for f in ['hospitals.csv','acs_wa.csv','county_population.csv']:
 x=pd.read_csv(r/f); print('\n',f,x.shape,x.columns.tolist()); print(x.head(4).to_string(index=False))