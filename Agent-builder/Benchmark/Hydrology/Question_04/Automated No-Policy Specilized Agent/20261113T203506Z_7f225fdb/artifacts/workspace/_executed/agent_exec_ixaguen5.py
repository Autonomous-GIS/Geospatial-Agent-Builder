import shutil
for c in ['gdalinfo','gdaldem','grass','saga_cmd','whitebox_tools','otbcli_ComputeLuminance']:
 print(c,shutil.which(c))
import rasterio,os,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'H01_lancaster_dem.tif')
with rasterio.open(p) as r:
 a=r.read(1,masked=True); print('stats',a.min(),a.max(),a.mean(),'mask',np.ma.count_masked(a),'transform',r.transform)
