import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_fl.csv')
df=pd.read_csv(p,nrows=5,dtype=str)
print(df.columns.tolist()); print(df.to_string(index=False)); print(pd.read_csv(p).shape)
import geopandas as gpd
q=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_fl.gpkg')
print(gpd.list_layers(q))