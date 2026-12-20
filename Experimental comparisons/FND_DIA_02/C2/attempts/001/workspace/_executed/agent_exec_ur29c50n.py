import os, json, rasterio, geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
for name in ['elevation_tx.tif','landcover_tx.tif']:
 with rasterio.open(p/name) as ds:
  print('\n',name,'driver',ds.driver,'size',ds.width,ds.height,'count',ds.count,'dtype',ds.dtypes,'crs',ds.crs,'transform',ds.transform,'bounds',ds.bounds,'nodata',ds.nodata,'res',ds.res,'block',ds.block_shapes,'units',ds.units,'scales',ds.scales,'offsets',ds.offsets,'maskflags',ds.mask_flag_enums)
  print('tags', {k:v for k,v in ds.tags().items() if k not in []})
g=gpd.read_file(p/'counties.geojson')
print('\nvector',g.crs,g.shape,g.columns.tolist())
print(g[['NAME','STATE_NAME']].head(4).to_string() if 'NAME' in g and 'STATE_NAME' in g else g.head(3).to_string())
print('Travis matches')
for col in g.columns:
 if g[col].dtype=='object':
  m=g[col].astype(str).str.contains('Travis',case=False,na=False)
  if m.any(): print(col,g.loc[m].drop(columns='geometry').to_dict('records'))
