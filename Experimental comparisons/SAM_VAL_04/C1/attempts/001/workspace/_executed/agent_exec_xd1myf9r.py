import geopandas as gpd, pandas as pd, os
root=os.environ['AGENT_DATA_DIR']; f=root+'/tracts_az.gpkg'
print(gpd.list_layers(f))
h=pd.read_csv(root+'/hospitals.csv'); print(h.shape, h.columns.tolist()); print(h.head().to_string()); print(h.dtypes)
