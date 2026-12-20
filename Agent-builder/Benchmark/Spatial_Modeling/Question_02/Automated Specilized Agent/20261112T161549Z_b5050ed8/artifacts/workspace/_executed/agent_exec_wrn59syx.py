import geopandas as gpd, os, numpy as np, pandas as pd
D=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); g=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg'))
for name,x in [('monitors',m),('grid',g)]:
 print(name,'bounds',x.total_bounds,'geom types',x.geom_type.value_counts().to_dict())
 print('centroid bounds',x.geometry.centroid.total_bounds)
print('vals',m.pm25_ug_m3.describe().to_dict())
print('monitor sites count',m.site_id.nunique(),'duplicates',m.site_id.duplicated().sum())
print('grid count',g.location_id.nunique(),'dupes',g.location_id.duplicated().sum())
print('monitor coordinate ranges',m.longitude.min(),m.longitude.max(),m.latitude.min(),m.latitude.max())
print('grid first coords',[(x,y) for x,y in zip(g.geometry.x.head(8),g.geometry.y.head(8))])