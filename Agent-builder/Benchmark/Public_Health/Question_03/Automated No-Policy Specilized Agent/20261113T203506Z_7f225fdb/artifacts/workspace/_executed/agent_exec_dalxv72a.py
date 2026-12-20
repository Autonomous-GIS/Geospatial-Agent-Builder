import pandas as pd, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['places_nyc_tracts.csv','svi_nyc_tracts.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p)
 print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False)); print(df.dtypes.to_string())
for f in ['places_tracts_bronx.gpkg','places_tracts_brooklyn.gpkg','places_tracts_queens.gpkg']:
 p=os.path.join(D,f); g=gpd.read_file(p)
 print('\n',f, g.shape, g.crs, g.columns.tolist()); print(g.head(2).drop(columns='geometry').to_string(index=False)); print(g.total_bounds)