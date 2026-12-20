import geopandas as gpd, pandas as pd, os, json, pathlib, importlib.metadata as md
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('versions', {x:md.version(x) for x in ['geopandas','shapely','pyogrio','matplotlib','pyproj'] if __import__('importlib').util.find_spec(x)})
print('layers',gpd.list_layers(p/'roads_pa.gpkg'))
print('county layers?')
c=gpd.read_file(p/'counties.geojson', rows=2)
print('county cols',c.columns.tolist(),c.crs, c.geom_type.tolist());print(c.drop(columns='geometry').to_string(index=False))
h=pd.read_csv(p/'hospitals.csv',nrows=5); print('hospital cols',h.columns.tolist()); print(h.to_string(index=False));print('dtypes',h.dtypes.to_dict())
