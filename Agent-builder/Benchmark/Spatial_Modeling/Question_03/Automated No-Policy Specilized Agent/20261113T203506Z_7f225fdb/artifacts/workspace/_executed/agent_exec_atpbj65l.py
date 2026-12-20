import geopandas as gpd, os, numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'pm25_2024_screening_estimates.gpkg'
import pyogrio
print('layers',pyogrio.list_layers(p))
e=gpd.read_file(p,layer='grid_idw_estimates'); m=gpd.read_file(p,layer='monitor_observations')
print('readback',len(e),len(m),'CRS',e.crs,m.crs,'geom',e.geom_type.unique(),m.geom_type.unique())
print('estimate nulls',e.pm25_screen_ug_m3.isna().sum(),'finite',np.isfinite(e.pm25_screen_ug_m3).all(),'range',e.pm25_screen_ug_m3.min(),e.pm25_screen_ug_m3.max())
print('nearest distances km',e.nearest_monitor_km.min(),e.nearest_monitor_km.median(),e.nearest_monitor_km.max())
print('map exists', (Path(os.environ['AGENT_WORKSPACE'])/'pm25_2024_screening_map.png').exists())