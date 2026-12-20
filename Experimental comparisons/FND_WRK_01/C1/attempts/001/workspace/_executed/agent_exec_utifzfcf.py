import geopandas as gpd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(p)
print(g.crs,g.shape,g.columns.tolist(),g[g.STATEFP=='53'].shape)
print(g[g.STATEFP=='53'][['GEOID','NAME']].head())