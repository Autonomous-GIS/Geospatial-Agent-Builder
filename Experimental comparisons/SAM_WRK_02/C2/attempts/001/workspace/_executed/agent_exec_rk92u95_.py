import rasterio, json, os, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['elevation_wa.tif','landcover_wa.tif']:
 p=D/fn
 with rasterio.open(p) as s:
  print('\n',fn, 'driver',s.driver,'shape',s.height,s.width,'count',s.count,'dtype',s.dtypes,'crs',s.crs,'transform',s.transform,'res',s.res,'bounds',s.bounds,'nodata',s.nodata)
  print('units',s.units,'descriptions',s.descriptions,'tags',s.tags(),'bandtags',s.tags(1),'maskflags',s.mask_flag_enums)
  print('block',s.block_shapes)
print('\ngeojson')
g=gpd.read_file(D/'counties.geojson'); print(g.crs, g.columns, len(g)); print(g.head().to_string())
