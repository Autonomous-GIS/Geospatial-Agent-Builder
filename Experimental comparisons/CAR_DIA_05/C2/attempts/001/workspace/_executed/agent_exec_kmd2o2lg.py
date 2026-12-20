import os, geopandas as gpd,pandas as pd,shapely
from pathlib import Path
r=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg'); print('shapely',shapely.__version__,'normal?',hasattr(r.geometry.iloc[0],'normalize'))
r['km']=r.to_crs(5070).geometry.length/1000
r['rawkey']=r.geometry.to_wkb();r['nkey']=r.geometry.normalize().to_wkb()
for key in ('rawkey','nkey'):
 u=r.drop_duplicates(['county_geoid',key])
 print(key, 'unique rows',len(u),'km',u.km.sum(),'removed km',r.km.sum()-u.km.sum(),'dedup extras',len(r)-len(u))
