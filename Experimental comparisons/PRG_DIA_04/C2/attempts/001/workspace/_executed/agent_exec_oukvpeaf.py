import geopandas as gpd, pandas as pd, pathlib, os
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['acs_pa.csv','hospitals.csv']:
 df=pd.read_csv(D/f); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False))
g=gpd.read_file(D/'tracts_pa.gpkg'); print('\ntracts',g.shape, g.crs, g.columns.tolist(),g.geom_type.value_counts().to_dict()); print(g.head(2).to_string(index=False)); print('bounds',g.total_bounds,'null/empty/invalid',g.geometry.isna().sum(),g.geometry.is_empty.sum(),(~g.geometry.is_valid).sum())