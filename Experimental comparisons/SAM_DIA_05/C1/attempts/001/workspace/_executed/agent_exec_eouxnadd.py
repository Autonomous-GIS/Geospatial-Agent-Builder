import os, geopandas as gpd, pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
try:
 import pyogrio; print('pyogrio',pyogrio.__version__)
except Exception as e: print(e)
for fn in ['tracts_az.gpkg','roads_az.gpkg']:
 print(fn, gpd.read_file(p/fn,columns=['county_geoid'] if 'roads' in fn else ['GEOID']).shape)
