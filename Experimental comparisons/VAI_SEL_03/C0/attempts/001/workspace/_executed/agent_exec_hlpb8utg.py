import os, geopandas as gpd, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
print(gpd.list_layers(p))
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
print(h.shape, h.columns.tolist()); print(h.head().to_string())
