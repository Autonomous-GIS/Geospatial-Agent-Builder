import pandas as pd, geopandas as gpd, json, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','acs_wa.csv']:
 d=pd.read_csv(r/f,nrows=5); print('\n',f,d.columns.tolist()); print(d.head(3).to_string(index=False))
for f in ['tracts_wa.gpkg','counties.geojson']:
 d=gpd.read_file(r/f); print('\n',f,'rows',len(d),'crs',d.crs,'cols',d.columns.tolist()); print(d.drop(columns='geometry').head(3).to_string(index=False)); print('geom types',d.geom_type.value_counts().to_dict())
