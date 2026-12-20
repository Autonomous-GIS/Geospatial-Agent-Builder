import os, pandas as pd, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']
for f in ['acs_fl.csv','hospitals.csv']:
 d=pd.read_csv(os.path.join(root,f),nrows=5)
 print('\n',f, d.shape, d.dtypes.to_dict(), '\n',d.to_string(index=False))
t=gpd.read_file(os.path.join(root,'tracts_fl.gpkg'))
print('\ntracts',t.shape,t.crs, t.columns.tolist(),t.geom_type.value_counts().to_dict())
print(t.head(2).to_string())