import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg'); g=gpd.read_file(p)
try:
 r=g.to_crs('EPSG:2263'); print('reproject ok',r.total_bounds)
except Exception as e: print('reproject failed',repr(e))