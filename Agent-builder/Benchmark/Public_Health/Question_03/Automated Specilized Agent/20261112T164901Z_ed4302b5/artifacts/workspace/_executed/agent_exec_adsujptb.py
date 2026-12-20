import os, pandas as pd, geopandas as gpd, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
for f in ['places_nyc_tracts.csv','svi_nyc_tracts.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False)); print(df.dtypes.to_dict())
for f in ['places_tracts_bronx.gpkg','places_tracts_brooklyn.gpkg','places_tracts_queens.gpkg']:
 p=os.path.join(D,f); x=gpd.read_file(p); print('\n',f,x.shape,x.crs,x.columns.tolist()); print(x.drop(columns='geometry').head(2).to_string(index=False))
