import os, pandas as pd, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 df=pd.read_csv(D/f); print('\n',f,df.shape,df.dtypes.to_dict()); print(df.head(4).to_string(index=False)); print(df.isna().sum().to_dict())
print('GPKG layers',gpd.list_layers(D/'tracts_az.gpkg'))
g=gpd.read_file(D/'tracts_az.gpkg'); print('tracts',g.shape,'crs',g.crs,'geom',g.geometry.geom_type.value_counts().to_dict()); print(g.columns.tolist()); print(g.head(2).drop(columns='geometry').to_string(index=False));
c=gpd.read_file(D/'counties.geojson'); print('counties',c.shape,'crs',c.crs,c.columns.tolist()); print(c.head().drop(columns='geometry').to_string(index=False))