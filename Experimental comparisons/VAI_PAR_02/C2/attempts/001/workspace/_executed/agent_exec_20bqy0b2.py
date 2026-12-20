import os,pandas as pd, geopandas as gpd, pathlib
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(D/'hospitals.csv')
print('hosp shape',h.shape,'cols',list(h.columns)); print(h.head(8).to_string(index=False)); print(h.dtypes.to_string())
print('tract layers',gpd.list_layers(D/'tracts_fl.gpkg'))
