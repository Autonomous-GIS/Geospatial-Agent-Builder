import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['acs_pa.csv','hospitals.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p); print('\n',f,df.shape,df.columns.tolist()); print(df.head(5).to_string(index=False))
for f in ['counties.geojson','tracts_pa.gpkg']:
 p=os.path.join(D,f); g=gpd.read_file(p); print('\n',f,g.shape,g.crs,g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string(index=False)); print('geom',g.geom_type.value_counts().to_dict())