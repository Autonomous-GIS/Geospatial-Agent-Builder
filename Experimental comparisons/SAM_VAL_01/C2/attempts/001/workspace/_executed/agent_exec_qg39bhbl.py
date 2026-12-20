import os,pandas as pd, geopandas as gpd,pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(p/'acs_wa.csv',nrows=5)
print(d.columns.tolist()); print(d.to_string(index=False))
g=gpd.read_file(p/'tracts_wa.gpkg',rows=5)
print('geo',g.crs,g.columns.tolist(),g.to_string(index=False))