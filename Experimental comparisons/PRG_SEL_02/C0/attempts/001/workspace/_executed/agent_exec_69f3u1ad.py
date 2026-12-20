import os,subprocess,sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
cmd=[sys.executable,str(ws/'developed_area.py'),str(data/'landcover_az.tif'),str(data/'tracts_az.gpkg'),str(ws/'maricopa_developed.gpkg'),'--validation-csv',str(ws/'validation.csv'),'--layer','tracts']
r=subprocess.run(cmd,capture_output=True,text=True,timeout=120)
print('cli exit',r.returncode,'stderr',r.stderr[-600:])
print('files',[(x.name,x.stat().st_size) for x in [ws/'developed_area.py',ws/'maricopa_developed.gpkg',ws/'validation.csv']])
import pandas as pd, geopandas as gpd
v=pd.read_csv(ws/'validation.csv',dtype={'GEOID':str,'county_geoid':str}); g=gpd.read_file(ws/'maricopa_developed.gpkg',layer='developed_share')
print('validation rows/status',len(v),v.validation_status.value_counts().to_dict(),'geoid match',set(v.GEOID)==set(g.GEOID))
print('gpkg CRS/count/counties',g.crs,len(g),g.STATEFP.unique().tolist(),g.COUNTYFP.unique().tolist())
print('pixels',g.valid_pixel_count.sum(),g.developed_pixel_count.sum(),'share total',g.developed_area_m2.sum()/g.valid_area_m2.sum())
