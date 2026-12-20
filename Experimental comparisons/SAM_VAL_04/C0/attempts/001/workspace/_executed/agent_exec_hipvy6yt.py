import geopandas as gpd, pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
print(gpd.list_layers(p))
h=gpd.read_file(p, rows=3); print(h.dtypes); print(h.head().to_string()); print('crs',h.crs)
c=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')); print(c.shape, c.dtypes); print(c.head().to_string()); print(c.isna().sum().to_dict())