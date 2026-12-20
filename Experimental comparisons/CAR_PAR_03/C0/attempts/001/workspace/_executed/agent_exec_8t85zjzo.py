import os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_az.csv')
df=pd.read_csv(p,nrows=5)
print(df.columns.tolist());print(df.to_string(index=False))
import geopandas as gpd
q=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
print(gpd.list_layers(q))
