import os,pandas as pd, geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_wa.csv']:
 p=os.path.join(base,f); df=pd.read_csv(p,nrows=5); print('\n',f,df.shape,df.columns.tolist()); print(df.to_string(index=False))
g=gpd.read_file(os.path.join(base,'tracts_wa.gpkg')); print('\ntract',len(g),g.columns.tolist(),g.crs); print(g.head(3).drop(columns='geometry').to_string(index=False))
