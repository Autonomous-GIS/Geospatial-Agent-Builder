import geopandas as gpd, pandas as pd, os
p=os.environ['AGENT_DATA_DIR']+'/tracts_wa.gpkg'
g=gpd.read_file(p)
print(g.shape, g.crs, g.columns.tolist())
print(g.dtypes.to_string())
print(g[['GEOID']].head())
print(g['GEOID'].astype(str).str.len().value_counts().to_dict())
