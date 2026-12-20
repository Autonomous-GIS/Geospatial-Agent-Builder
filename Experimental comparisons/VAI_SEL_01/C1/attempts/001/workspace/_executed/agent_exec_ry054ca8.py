import geopandas as gpd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.list_layers(D/'tracts_az.gpkg'); print(g)
t=gpd.read_file(D/'tracts_az.gpkg', rows=2); print('tracts crs',t.crs,'shape sample',t.shape,'cols',t.columns.tolist()); print(t.drop(columns='geometry').to_string(index=False)); print('geom',t.geometry.geom_type.tolist())
c=gpd.read_file(D/'counties.geojson'); print('\ncounty',c.shape,c.crs,c.columns.tolist()); print(c.head(2).drop(columns='geometry').to_string(index=False)); print(c.geometry.geom_type.value_counts())
