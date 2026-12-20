import os,subprocess,rasterio,pyproj
ws=os.environ['AGENT_WORKSPACE'];
# candidate high absolute accumulation near reported station: UTM from raster row 2383 col 2788? output prior negative min rad 10 at row/col not stored; recompute
import numpy as np
with rasterio.open(ws+'/dem_accumulation.tif') as d:
 a=d.read(1); pxy=pyproj.Transformer.from_crs(4326,26918,always_xy=True).transform(-76.277181,40.050097); r,c=d.index(*pxy)
 s=a[r-10:r+11,c-10:c+11]; rr0,cc0=np.unravel_index(np.argmin(s),s.shape); rr=r-10+rr0;cc=c-10+cc0;xx,yy=d.xy(rr,cc)
 print('candidate',rr,cc,xx,yy,a[rr,cc])
script=ws+'/test_snap.sh'
open(script,'w').write(f'''#!/bin/bash
set -e
r.water.outlet input=drain output=basin_snap coordinates={xx},{yy} --overwrite
r.out.gdal input=basin_snap output="{ws}/dem_basin_snap.tif" format=GTiff createopt="COMPRESS=LZW" --overwrite
''');os.chmod(script,0o755)
r2=subprocess.run(['grass',ws+'/grassdb/lancaster/PERMANENT','--exec',script],capture_output=True,text=True,timeout=300)
print('grass',r2.returncode,'out',r2.stdout[-500:],'err',r2.stderr[-500:])
with rasterio.open(ws+'/dem_basin_snap.tif') as d:
 x=d.read(1);print('basin values',np.unique(x,return_counts=True),'cell1',int((x==1).sum()),'area km2',int((x==1).sum())*100/1e6,'bounds',d.bounds)
