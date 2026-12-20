import rasterio, geopandas as gpd, json, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(r/'landcover_pa.tif') as s:
 print('rasterio',rasterio.__version__,'gpd',gpd.__version__)
 print('crs',s.crs,'shape',s.width,s.height,'count',s.count,'dtype',s.dtypes,'nodata',s.nodata,'res',s.res,'bounds',s.bounds,'transform',s.transform,'compress',s.compression,'descriptions',s.descriptions,'units',s.units,'tags',s.tags())
 print('mask flags',s.mask_flag_enums, 'block',s.block_shapes)
v=gpd.read_file(r/'counties.geojson')
print('vector len',len(v),'crs',v.crs,'cols',v.columns,'geom types',v.geom_type.value_counts().to_dict())
print(v.head(2).to_string())
print('county matches',v[v.astype(str).apply(lambda c:c.str.contains('Centre',case=False)).any(axis=1)].to_string(index=False))