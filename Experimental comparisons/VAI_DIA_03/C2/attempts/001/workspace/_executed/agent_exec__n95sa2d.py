import geopandas as gpd, pathlib, os, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('gpd',gpd.__version__)
print('layers',gpd.list_layers(root/'tracts_fl.gpkg'))
c=gpd.read_file(root/'counties.geojson'); print('county',len(c),c.crs,c.columns.tolist(),c.geom_type.value_counts().to_dict()); print(c.drop(columns='geometry').head(3).to_string())
t=gpd.read_file(root/'tracts_fl.gpkg'); print('tract',len(t),t.crs,t.columns.tolist(),t.geom_type.value_counts().to_dict()); print(t.drop(columns='geometry').head(3).to_string())