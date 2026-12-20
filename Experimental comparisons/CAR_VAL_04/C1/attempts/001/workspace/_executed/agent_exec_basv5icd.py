import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(p)
print(g.crs,len(g),g.columns.tolist())
print(g.head(2).to_string())
print(g[g.astype(str).apply(lambda c:c.str.contains('Centre',case=False,na=False)).any(axis=1)].to_string(index=False)[:2000])
