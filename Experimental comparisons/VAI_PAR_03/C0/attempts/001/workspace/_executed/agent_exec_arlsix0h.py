import pandas as pd, os, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_pa.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p); print('\n',f,df.shape,df.columns.tolist()); print(df.head().to_string(index=False)); print(df.dtypes)
g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); print('\ntracts',g.shape,g.crs,g.columns.tolist()); print(g.head().drop(columns='geometry').to_string(index=False)); print(g.dtypes)