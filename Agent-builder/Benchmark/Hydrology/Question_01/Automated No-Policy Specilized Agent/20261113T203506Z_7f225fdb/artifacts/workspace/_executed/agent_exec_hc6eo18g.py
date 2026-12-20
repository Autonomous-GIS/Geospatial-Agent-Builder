import geopandas as gpd, os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'H02_regional.gpkg'); g=gpd.read_file(p)
for c in ['source_layer','hutype','humod','huc8','huc12','tohuc']:
 print(c, g[c].nunique(dropna=False),g[c].value_counts(dropna=False).head(20).to_dict())
print(g[['huc8','huc12','name','areasqkm','tohuc']].sort_values(['huc8','huc12'],na_position='first').to_string(index=False))