import geopandas as gpd, pandas as pd, pathlib, os, json
from importlib.metadata import version
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('versions', {x:version(x) for x in ['geopandas','shapely','pyproj','pandas']})
print('layers',gpd.list_layers(p/'tracts_az.gpkg').to_dict('records'))
g=gpd.read_file(p/'tracts_az.gpkg',rows=5)
print('tract crs',g.crs,'types',g.geom_type.value_counts().to_dict(),'columns',list(g.columns))
print(g.drop(columns='geometry').head().to_string(index=False))
h=pd.read_csv(p/'hospitals.csv',nrows=5)
print('hospital columns',list(h.columns)); print(h.to_string(index=False))