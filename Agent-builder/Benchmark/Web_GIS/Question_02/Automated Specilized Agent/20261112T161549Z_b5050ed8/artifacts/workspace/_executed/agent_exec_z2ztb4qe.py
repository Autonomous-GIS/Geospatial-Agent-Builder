import geopandas as gpd, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); p=gpd.read_file(base/'park_property_footprints_nyc.gpkg'); p=p[p.borough=='B']; n=gpd.read_file(base/'nta_brooklyn.gpkg')
try:
 print('crs converted',p.to_crs(2263).total_bounds)
except Exception as e: print(type(e).__name__,e)
