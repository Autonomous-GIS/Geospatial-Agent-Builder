import os,geopandas as gpd
x=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/watershed_boundary_a.gpkg')
for layer,g in x.groupby('source_layer'):
 print('layer',layer,'rows',len(g),'nulls', {c:int(g[c].isna().sum()) for c in ['huc8','huc12','hutype','humod','tohuc'] if c in g})
 print(g[['objectid','name','huc8','huc12','hutype','humod','tohuc']].head(3).to_string(index=False))