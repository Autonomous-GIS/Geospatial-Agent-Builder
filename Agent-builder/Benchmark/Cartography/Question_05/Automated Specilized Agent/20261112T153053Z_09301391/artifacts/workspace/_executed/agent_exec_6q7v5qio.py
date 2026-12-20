import os, pyproj, json, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
from shapely import ops
from pyproj import Geod
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'park_property_area_nta.gpkg')
print('proj',pyproj.__version__,pyproj.datadir.get_data_dir(),os.environ.get('PROJ_LIB'),os.environ.get('PROJ_DATA'))
print('crs',g.crs)
# calculate geodesic area using WGS84 ellipsoid
geod=Geod(ellps='WGS84')
areas=np.array([abs(geod.geometry_area_perimeter(x)[0]) for x in g.geometry])
ratio=g.park_property_m2/(g.park_property_fraction.replace(0,np.nan))
delta=(ratio-areas)/areas
print('area ratio inferred over geodesic',delta.describe(percentiles=[.1,.5,.9]).to_dict())
print('sample geom area / inferred / shape area')
for i in [0,1,10,50,100,200]:
 print(g.loc[i,'ntaname'],areas[i],ratio.iloc[i],g.loc[i,'shape_area'],g.loc[i,'park_property_fraction'])
# what shape area units? compare geodesic area
print('shape area ratios',pd.to_numeric(g.shape_area,errors='coerce').div(areas).describe().to_dict())
try:
 print(g.to_crs('EPSG:2263').geometry.area.describe().to_dict())
except Exception as e: print('transform err',repr(e))
