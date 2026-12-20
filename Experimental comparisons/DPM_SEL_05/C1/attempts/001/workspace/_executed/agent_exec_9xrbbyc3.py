import geopandas as gpd, pathlib, os, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
g=gpd.read_file(p); print(g.shape,g.crs,list(g.columns)); print(g.head(2).to_string()); print(g.dtypes)
