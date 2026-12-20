import pandas as pd, geopandas as gpd, pathlib, os, json
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
csv=pd.read_csv(D/'acs_wa.csv', nrows=5)
print(csv.columns.tolist()); print(csv.to_string(index=False))
g=gpd.read_file(D/'tracts_wa.gpkg', rows=3)
print('layers',gpd.list_layers(D/'tracts_wa.gpkg')); print(g.crs, g.columns.tolist()); print(g.drop(columns='geometry').to_string(index=False))