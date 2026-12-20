import os,json
from pathlib import Path
import rasterio
from rasterio import features
root=Path(os.environ['AGENT_DATA_DIR'])
p=root/'landcover_pa.tif'
with rasterio.open(p) as s:
 print('driver',s.driver,'size',s.width,s.height,'count',s.count,'dtype',s.dtypes,'crs',s.crs,'transform',s.transform,'bounds',s.bounds,'nodata',s.nodata,'block_shapes',s.block_shapes,'compression',s.compression,'maskflags',s.mask_flag_enums)
 print('descriptions',s.descriptions,'units',s.units,'scales',s.scales,'offsets',s.offsets,'tags',s.tags())
 for i in range(1,s.count+1): print('band tags',i,s.tags(i))
# geojson inspect
v=json.loads((root/'counties.geojson').read_text())
print('geojson type',v.get('type'),'crs',v.get('crs'),'nfeatures',len(v['features']))
for f in v['features'][:2]: print(f['properties'],f['geometry']['type'])
print('properties keys',sorted({k for f in v['features'] for k in f['properties']}))
