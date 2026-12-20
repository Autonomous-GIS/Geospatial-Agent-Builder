import pandas as pd, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_wa.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False))
g=gpd.read_file(os.path.join(D,'tracts_wa.gpkg')); print('\ntracts',g.shape,g.crs,g.columns.tolist()); print(g.head(2).to_string(index=False)); print(g.geometry.geom_type.value_counts())