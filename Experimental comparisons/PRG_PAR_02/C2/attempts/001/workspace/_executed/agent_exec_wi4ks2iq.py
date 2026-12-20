import rasterio, json, pathlib, os
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('rasterio',rasterio.__version__)
for fn in ['elevation_pa.tif','landcover_pa.tif']:
 with rasterio.open(root/fn) as d:
  print('\n',fn)
  print('crs',d.crs,'transform',d.transform,'shape',d.width,d.height,'bounds',d.bounds,'count',d.count,'dtype',d.dtypes,'nodata',d.nodatavals,'units',d.units,'descs',d.descriptions,'scales',d.scales,'offsets',d.offsets)
  print('mask flags',d.mask_flag_enums,'colorinterp',d.colorinterp,'block_shapes',d.block_shapes,'tags',d.tags())
  print('overview',d.overviews(1))
with open(root/'counties.geojson') as f: gj=json.load(f)
print('\ngeojson',gj.keys(),len(gj.get('features',[])))
for feat in gj['features']:
 props=feat.get('properties',{})
 if any('centre' in str(v).lower() for v in props.values()): print(props,feat['geometry']['type'])
