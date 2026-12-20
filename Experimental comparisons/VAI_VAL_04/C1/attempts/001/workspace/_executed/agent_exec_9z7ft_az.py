import pandas as pd, os, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['acs_pa.csv','pm25_daily.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False)); print(df.dtypes.to_dict())
g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); print('\ntracts',g.shape,g.columns.tolist(),g.crs); print(g.head(2).drop(columns='geometry').to_string(index=False));