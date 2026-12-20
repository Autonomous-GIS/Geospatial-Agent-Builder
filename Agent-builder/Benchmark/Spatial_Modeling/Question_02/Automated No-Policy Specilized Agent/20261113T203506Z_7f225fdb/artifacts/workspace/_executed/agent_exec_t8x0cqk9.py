import geopandas as gpd, os, numpy as np
D=os.environ['AGENT_DATA_DIR']
m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
g=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg'))
for name,x in [('monitors',m),('grid',g)]:
 print(name,'bounds',x.total_bounds,'centroid',x.geometry.unary_union.centroid.x,x.geometry.unary_union.centroid.y)
 print('pm summary' if name=='monitors' else '', m.pm25_ug_m3.describe().to_dict() if name=='monitors' else '')
print('mon xy samples',m[['longitude','latitude']].describe().to_string())
print('grid coords sample',[(p.x,p.y) for p in g.geometry.head(8)])