import geopandas as gpd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(p)
print(g.shape,g.crs,g.columns)
print(g.head(3).to_string())
print(g[g.astype(str).apply(lambda c:c.str.contains('Maricopa',case=False)).any(axis=1)].to_string())