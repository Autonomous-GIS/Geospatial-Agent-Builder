import os,rasterio
from pathlib import Path
for nm in ['elevation_pa.tif','landcover_pa.tif']:
 with rasterio.open(Path(os.environ['AGENT_DATA_DIR'])/nm) as d:
  print(nm,'gcps',len(d.gcps[0]),'gcp_crs',d.gcps[1],'rpcs',d.rpcs,'maskflags',d.mask_flag_enums,'mask counts',[(d.read_masks(i)!=0).sum() for i in range(1,d.count+1)],'nodata',d.nodatavals)
