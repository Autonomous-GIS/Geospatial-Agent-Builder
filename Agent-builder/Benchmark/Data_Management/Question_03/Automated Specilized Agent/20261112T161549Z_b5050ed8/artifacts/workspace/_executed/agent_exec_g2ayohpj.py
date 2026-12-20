import os,geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);W=Path(os.environ['AGENT_WORKSPACE'])
p=W/'brooklyn_facilities.staging.gpkg'; n=gpd.read_file(D/'nta_brooklyn.gpkg').drop(columns=[':id',':version',':created_at',':updated_at','fid'],errors='ignore')
try:
 n.to_file(p,layer='nta_test',driver='GPKG',mode='a',engine='pyogrio',index=False)
 print('pyogrio append works')
except Exception as e: print(type(e).__name__,repr(e))
