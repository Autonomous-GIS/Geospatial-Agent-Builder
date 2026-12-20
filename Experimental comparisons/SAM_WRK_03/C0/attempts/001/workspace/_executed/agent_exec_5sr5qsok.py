import os, pandas as pd, geopandas as gpd
r=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(r+'/acs_pa.csv'); print(df.shape, df.columns.tolist()); print(df.head(4).to_string(index=False));
g=gpd.read_file(r+'/tracts_pa.gpkg'); print(g.shape,g.columns.tolist(),g.crs); print(g.head(2).drop(columns='geometry').to_string(index=False)); print(g.dtypes)