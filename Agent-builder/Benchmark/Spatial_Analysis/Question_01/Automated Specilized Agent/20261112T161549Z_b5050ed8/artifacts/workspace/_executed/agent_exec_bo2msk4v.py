import os,geopandas as gpd, pyproj
D=os.environ['AGENT_DATA_DIR']
try:
 x=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg')).to_crs(2263)
 print('reproject success',x.geometry.area.iloc[0], 'CRS',x.crs)
except Exception as e: print('reproject failed',repr(e))
