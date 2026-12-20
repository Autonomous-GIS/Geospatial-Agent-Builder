import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
p=D+'/acs_pa.csv'
df=pd.read_csv(p,nrows=5); print(df.to_string()); print(pd.read_csv(p,nrows=0).columns.tolist())
gp=gpd.read_file(D+'/tracts_pa.gpkg'); print(gp.shape, gp.columns.tolist(), gp.crs); print(gp.head(3).drop(columns='geometry').to_string())