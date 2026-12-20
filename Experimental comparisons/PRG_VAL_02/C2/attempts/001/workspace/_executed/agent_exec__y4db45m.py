import rasterio, json, pathlib, os, collections, numpy as np
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
rp=root/'landcover_fl.tif'
with rasterio.open(rp) as ds:
 print('rasterio',rasterio.__version__,'driver',ds.driver,'shape',ds.height,ds.width,'count',ds.count,'dtype',ds.dtypes,'crs',ds.crs,'transform',ds.transform,'bounds',ds.bounds,'nodata',ds.nodata,'units',ds.units,'descs',ds.descriptions,'scales',ds.scales,'offsets',ds.offsets,'tags',ds.tags())
 print('block',ds.block_shapes)
 a=ds.read(1,masked=True)
 print('mask valid',int((~np.ma.getmaskarray(a)).sum()),'minmax',a.min(),a.max())
 print('unique',collections.Counter(a.compressed().tolist()).most_common(30))
cp=root/'counties.geojson'; g=json.load(open(cp))
print('geojson keys',g.keys(),'features',len(g['features']))
for f in g['features'][:2]: print(f['properties'],f['geometry']['type'],len(json.dumps(f['geometry'])))
print('props keys',g['features'][0]['properties'].keys())
print('Miami hits')
for f in g['features']:
 p=f['properties']
 if any('miami' in str(v).lower() for v in p.values()): print(p)
