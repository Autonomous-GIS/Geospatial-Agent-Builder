import geopandas as gpd, pandas as pd, os
path=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(path+'/counties.geojson')
print(g.crs, g.columns, g.shape); print(g.STATEFP.value_counts().to_dict());
print('TX polygons',len(g[g.STATEFP.astype(str).str.zfill(2)=='48']))
