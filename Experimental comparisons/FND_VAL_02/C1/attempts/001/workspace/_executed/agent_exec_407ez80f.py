import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg'); g=gpd.read_file(p, layer='roads')
c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
print('roads',g.shape,g.crs,g.geom_type.value_counts(),g.columns.tolist())
print(g.head().drop(columns='geometry').to_string())
print('counties',c.shape,c.crs,c.columns.tolist(),c.geom_type.value_counts())
print(c.head().drop(columns='geometry').to_string())
print('null geometries roads',g.geometry.isna().sum(),'empty',g.geometry.is_empty.sum())