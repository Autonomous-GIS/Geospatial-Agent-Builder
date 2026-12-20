import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(p)
print(g.shape, g.crs, list(g.columns), g.geom_type.value_counts().to_dict())
print(g[['NAME','GEOID']].head(3).to_string(index=False) if {'NAME','GEOID'}<=set(g.columns) else g.head(1).to_string())
print(g.columns.tolist())