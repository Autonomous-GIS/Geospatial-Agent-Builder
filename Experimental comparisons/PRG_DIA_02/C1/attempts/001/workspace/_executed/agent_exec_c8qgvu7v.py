import os, json
base=os.environ['AGENT_DATA_DIR']
import rasterio
p=os.path.join(base,'elevation_wa.tif')
with rasterio.open(p) as s:
 print(s.profile)
 print('bounds',s.bounds,'res',s.res,'crs',s.crs,'nodata',s.nodata,'scales',s.scales,'offsets',s.offsets,'units',s.units,'maskflags',s.mask_flag_enums)
print(open(os.path.join(base,'counties.geojson')).read()[:1000])