import geopandas as gpd, pandas as pd, os, pathlib, inspect
print('geopandas',gpd.__version__)
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(base/'counties.geojson'); print('preds', c.sindex.valid_query_predicates)
h=pd.read_csv(base/'hospitals.csv',dtype=str); tx=h[h.state=='TX'].copy()
