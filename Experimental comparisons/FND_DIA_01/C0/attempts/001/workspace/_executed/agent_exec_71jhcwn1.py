import os,pandas as pd, geopandas as gpd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_fl.csv')
print(os.path.getsize(p))
df=pd.read_csv(p,nrows=5)
print(df.shape, list(df.columns)); print(df.to_string(index=False))
print('gpd read info')
g=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_fl.gpkg')
print(gpd.list_layers(g))