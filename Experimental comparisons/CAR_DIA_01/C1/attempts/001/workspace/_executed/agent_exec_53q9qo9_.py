import geopandas as gpd, os, pandas as pd
p=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(p,'counties.geojson'))
print(g.crs,g.columns.tolist(),g.total_bounds)
print(g[g.STATEFP=='48'].NAME.head().tolist(), len(g[g.STATEFP=='48']))
print(g[g.STATEFP=='48'][['GEOID','NAME']].head())
