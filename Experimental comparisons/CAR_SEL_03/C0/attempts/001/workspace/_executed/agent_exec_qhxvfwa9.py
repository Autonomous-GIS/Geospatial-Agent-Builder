import os, pandas as pd, geopandas as gpd
r=os.environ['AGENT_DATA_DIR']; csv=pd.read_csv(os.path.join(r,'acs_az.csv')); print(csv.shape); print(csv.columns.tolist()); print(csv.head(4).to_string())
g=gpd.read_file(os.path.join(r,'tracts_az.gpkg')); print('GPKG',g.shape, g.crs, g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string()); print(g.dtypes)