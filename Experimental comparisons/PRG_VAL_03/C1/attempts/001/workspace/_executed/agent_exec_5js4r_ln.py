import os, json, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']; cg=gpd.read_file(os.path.join(p,'counties.geojson'))
print(cg.crs, cg[cg.GEOID=='04019'].total_bounds if 'GEOID' in cg else cg.columns)
h=gpd.read_file(os.path.join(p,'hospitals.csv'))
