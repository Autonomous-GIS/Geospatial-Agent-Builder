import geopandas as gpd,pandas as pd, pathlib, os, json
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
f=D/'tracts_az.gpkg'
print('layers', gpd.list_layers(f))
g=gpd.read_file(f, rows=3)
print(g.crs, g.columns.tolist(), g.dtypes.to_dict()); print(g.drop(columns='geometry').to_string(index=False)); print('bounds',g.total_bounds)
for name in ['hospitals.csv','acs_az.csv']:
 df=pd.read_csv(D/name,nrows=5); print('\n',name,df.columns.tolist(),df.dtypes.astype(str).to_dict());print(df.to_string(index=False))