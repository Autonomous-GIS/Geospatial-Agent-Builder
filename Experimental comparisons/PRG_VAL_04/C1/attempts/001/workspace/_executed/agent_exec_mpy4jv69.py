import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv')
df=pd.read_csv(p)
print(df.shape);print(df.dtypes.to_string());print(df.head().to_string(index=False)); print(df.tail().to_string(index=False))
import geopandas as gpd
f=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_pa.gpkg')
print(gpd.list_layers(f))
