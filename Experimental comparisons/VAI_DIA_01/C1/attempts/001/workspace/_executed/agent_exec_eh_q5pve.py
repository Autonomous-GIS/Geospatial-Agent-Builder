import os, geopandas as gpd
q=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); g=gpd.read_file(q)
print(g.shape, g.crs, g.columns.tolist(), g.geom_type.value_counts().to_dict())
for c in g.columns:
 if g[c].dtype=='object': print(c,g[c].dropna().head(8).tolist())
print(g[g.apply(lambda r:any('King' in str(v) for v in r.values),axis=1)].to_string(index=False)[:1500])