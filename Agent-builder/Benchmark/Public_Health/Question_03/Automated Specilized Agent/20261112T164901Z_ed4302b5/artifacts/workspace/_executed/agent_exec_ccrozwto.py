import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']
for f in ['places_nyc_tracts.csv','svi_nyc_tracts.csv']:
 df=pd.read_csv(os.path.join(D,f)); print('\n'+f,df.shape); print(df.columns.tolist()); print(df.dtypes.value_counts().to_dict());
 print(df[['countyname','tractfips']].head().to_string(index=False) if 'countyname' in df else df.head(2).to_string(index=False))
for f in ['places_tracts_bronx.gpkg','places_tracts_brooklyn.gpkg','places_tracts_queens.gpkg']:
 x=gpd.read_file(os.path.join(D,f)); print('\n'+f,x.shape, x.crs, x.columns.tolist()); print(x.drop(columns='geometry').head(1).to_dict('records'))