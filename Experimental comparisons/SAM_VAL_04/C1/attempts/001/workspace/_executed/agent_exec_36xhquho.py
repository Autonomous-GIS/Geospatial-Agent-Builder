import geopandas as gpd, os
f=os.environ['AGENT_DATA_DIR']+'/tracts_az.gpkg'; g=gpd.read_file(f, rows=4); print(g.crs, g.columns.tolist()); print(g.head().drop(columns='geometry').to_string()); print(g.total_bounds if False else '')
g=gpd.read_file(f); print(g.crs, g.shape); print(g.dtypes); print(g.head(2).to_string())