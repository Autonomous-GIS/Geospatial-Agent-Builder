import os, geopandas as gpd, pandas as pd
p=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(p,'tracts_az.gpkg'))
print(g.shape, g.crs, g.columns.tolist()); print(g.head(2).to_string()); h=pd.read_csv(os.path.join(p,'hospitals.csv')); print('hosp',h.shape,h.columns.tolist()); print(h.head().to_string()); print(h.dtypes.to_string())