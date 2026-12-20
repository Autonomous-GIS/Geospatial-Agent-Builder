import os, geopandas as gpd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg'); g=gpd.read_file(p); print(g.shape,g.crs); print(g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string()); print(g.dtypes.to_string()); print(g.geometry.geom_type.value_counts()); print(g.total_bounds)
for c in g.columns:
 if c!='geometry':
  print(c, g[c].nunique(dropna=False),g[c].head(5).tolist())