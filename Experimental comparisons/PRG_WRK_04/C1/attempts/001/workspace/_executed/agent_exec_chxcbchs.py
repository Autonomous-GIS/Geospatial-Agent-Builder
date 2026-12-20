import rasterio, os, json
from pathlib import Path
root=os.environ['AGENT_DATA_DIR']
p=Path(root)/'landcover_pa.tif'
with rasterio.open(p) as s:
 print('meta',s.profile)
 print('bounds',s.bounds,'crs',s.crs,'dtype',s.dtypes,'nodata',s.nodata,'blocks',s.block_shapes,'maskflags',s.mask_flag_enums)
 print('tags',s.tags())
 print('band tags',s.tags(1))
 print('overviews',s.overviews(1))
try:
 import geopandas as gpd
 g=gpd.read_file(Path(root)/'counties.geojson')
 print('vector',g.shape,g.crs,g.columns.tolist())
 print(g.head().to_string())
 print(g.geometry.geom_type.value_counts())
except Exception as e: print('GPDERR',repr(e))
