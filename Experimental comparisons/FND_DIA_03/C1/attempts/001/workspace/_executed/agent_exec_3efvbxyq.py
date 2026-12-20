import os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_fl.csv')
df=pd.read_csv(p,nrows=5)
print(df.columns.tolist()); print(df.to_string(index=False)); print('size',os.path.getsize(p))
import geopandas as gpd
g=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_fl.gpkg')
print(gpd.list_layers(g))