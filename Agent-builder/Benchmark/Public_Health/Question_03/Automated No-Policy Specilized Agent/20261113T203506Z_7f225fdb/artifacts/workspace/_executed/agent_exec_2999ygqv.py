import pandas as pd, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['svi_nyc_tracts.csv']:
 df=pd.read_csv(os.path.join(D,f)); print(f,df.shape); print(df.columns.tolist()); print(df.head(4).to_string(index=False)); print(df.dtypes.to_string())
for f in ['places_tracts_bronx.gpkg','places_tracts_brooklyn.gpkg','places_tracts_queens.gpkg']:
 g=gpd.read_file(os.path.join(D,f)); print(f,g.shape,g.crs,g.columns.tolist());print(g.drop(columns='geometry').head(1).to_string(index=False));print(g.total_bounds)
