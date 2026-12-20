import os, pathlib, geopandas as gpd, pandas as pd
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
gp=root/'tracts_az.gpkg'
print(gpd.list_layers(gp))
df=pd.read_csv(root/'hospitals.csv', nrows=4)
print(df.to_string(index=False)); print('cols',pd.read_csv(root/'hospitals.csv',nrows=0).columns.tolist())
