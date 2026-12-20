import geopandas as gpd, os
from pathlib import Path
f=gpd.read_file(Path(os.getenv('AGENT_DATA_DIR'))/'nta_population_brooklyn.gpkg')
print(f.total_bounds, f.crs)
try:
 x=f.to_crs(2263); print('projected',x.total_bounds,x.crs)
except Exception as e: print(type(e).__name__,str(e)[:300])
print('geom types',f.geom_type.value_counts().to_dict())
