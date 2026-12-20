import geopandas as gpd, pandas as pd, pathlib, os, json, importlib.metadata as md
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('versions', {x:md.version(x) for x in ['geopandas','shapely','pyproj','pandas']})
gp=D/'tracts_az.gpkg'
print('layers',gpd.list_layers(gp))
g=gpd.read_file(gp, rows=3)
print('crs',g.crs,'bounds',g.total_bounds,'cols',g.columns.tolist())
print(g.drop(columns='geometry').to_string(index=False))
print('geom',g.geometry.geom_type.value_counts().to_dict())
h=pd.read_csv(D/'hospitals.csv')
print('hospital shape',h.shape,'cols',h.columns.tolist())
print(h.head(6).to_string(index=False))
print(h.dtypes.to_string())