import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv')
df=pd.read_csv(p,nrows=5)
print(df.shape, df.columns.tolist()); print(df.to_string(index=False))
import geopandas as gpd
f=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_pa.gpkg')
g=gpd.read_file(f,rows=5); print(g.crs,g.columns.tolist()); print(g.head().to_string())