import pandas as pd, geopandas as gpd, json, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 df=pd.read_csv(D/f); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False)); print(df.dtypes.to_dict())
counties=gpd.read_file(D/'counties.geojson'); print('\ncounties',counties.shape,counties.columns.tolist(),counties.crs); print(counties.head().drop(columns='geometry').to_string(index=False))
roads=gpd.read_file(D/'roads_az.gpkg',rows=3); print('\nroads',roads.shape,roads.columns.tolist(),roads.crs); print(roads.drop(columns='geometry').head().to_string(index=False))