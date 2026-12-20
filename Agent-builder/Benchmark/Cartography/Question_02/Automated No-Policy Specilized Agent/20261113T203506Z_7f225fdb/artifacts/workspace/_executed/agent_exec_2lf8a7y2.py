import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(D+'/park_property_area_nta.gpkg').to_crs(2263)
for b,d in g[g.boroname.isin(['Brooklyn','Queens'])].groupby('boroname'):
 print(b,d.total_bounds, 'width/height miles', (d.total_bounds[2]-d.total_bounds[0])/5280,(d.total_bounds[3]-d.total_bounds[1])/5280)
