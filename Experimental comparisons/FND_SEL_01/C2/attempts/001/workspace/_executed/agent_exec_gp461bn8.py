import geopandas as gpd, pandas as pd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(r/'hospitals.csv'); print('shape',h.shape,'cols',h.columns.tolist()); print(h.head(2).to_dict('records'))
co=gpd.read_file(r/'counties.geojson'); print('county cols',co.columns.tolist(),'n',len(co),'crs',co.crs); print(co.iloc[0].drop('geometry').to_dict())
t=gpd.read_file(r/'tracts_pa.gpkg', rows=1); print('tract crs',t.crs,'geom',t.geom_type.tolist()); print(t.iloc[0].drop('geometry').to_dict())