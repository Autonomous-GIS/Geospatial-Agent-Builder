import os
os.environ['PROJ_LIB']='/usr/share/proj'
import pyproj, geopandas as gpd
pyproj.datadir.set_data_dir('/usr/share/proj')
g=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg'))
print('projdata',pyproj.datadir.get_data_dir())
print(g.to_crs('EPSG:2263').total_bounds)
