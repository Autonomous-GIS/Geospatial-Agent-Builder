import os, pandas as pd
D=os.environ['AGENT_DATA_DIR']
p=os.path.join(D,'acs_az.csv')
df=pd.read_csv(p,nrows=5)
print(df.columns.tolist()); print(df.to_string(index=False))
import geopandas as gpd
q=os.path.join(D,'tracts_az.gpkg'); print(gpd.list_layers(q))
g=gpd.read_file(q,rows=3); print(g.columns.tolist(),g.crs); print(g.drop(columns='geometry').to_string(index=False))