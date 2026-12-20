import os,geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
nta=gpd.read_file(D/'nta_brooklyn.gpkg')
print(nta.columns.tolist())
print(nta[[':id',':version',':created_at',':updated_at']].head(2).to_string(index=False))
# try append with metadata colon columns removed only diagnostic
p=W/'diag.gpkg'
if p.exists():p.unlink()
# load existing facilities output stage if exists
try:
 fac=gpd.read_file(W/'brooklyn_facilities.staging.gpkg',layer='facilities_bk')
 print('facility stage',len(fac),fac.crs)
except Exception as e: print('stage read',repr(e))
try:
 nta.drop(columns=[':id',':version',':created_at',':updated_at','fid'],errors='ignore').to_file(p,layer='nta',driver='GPKG',engine='fiona',index=False)
 print('write NTA only success')
except Exception as e: print('write NTA only fail',repr(e))
