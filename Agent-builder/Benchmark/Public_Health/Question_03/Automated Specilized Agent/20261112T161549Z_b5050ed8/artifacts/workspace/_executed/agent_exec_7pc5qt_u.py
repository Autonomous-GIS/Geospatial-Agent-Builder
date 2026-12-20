import pandas as pd, geopandas as gpd, os, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['places_nyc_tracts.csv','svi_nyc_tracts.csv']:
 df=pd.read_csv(D/fn)
 print('\n',fn,df.shape)
 print(df.columns.tolist())
 print(df.head(3).to_string(index=False))
 print(df.dtypes.to_string())
for fn in ['places_tracts_bronx.gpkg','places_tracts_brooklyn.gpkg','places_tracts_queens.gpkg']:
 p=D/fn
 print('\n',fn, gpd.list_layers(p))
 gdf=gpd.read_file(p)
 print(gdf.shape,gdf.crs,gdf.columns.tolist())
 print(gdf.head(2).drop(columns='geometry').to_string(index=False))
