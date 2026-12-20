import geopandas as gpd, pandas as pd, os, sqlite3
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_brooklyn.gpkg')
try:
 g=gpd.read_file(p); print('gdf',g.shape,g.crs,g.geometry.geom_type.value_counts().to_dict()); print(g[['nta2020','ntaname']].head())
except Exception as e: print(type(e).__name__,e)