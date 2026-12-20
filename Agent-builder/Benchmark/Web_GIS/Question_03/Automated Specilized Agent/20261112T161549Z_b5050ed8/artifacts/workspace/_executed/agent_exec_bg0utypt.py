import os,pathlib,json,fiona,urllib.request,urllib.error,subprocess,sys,time,zipfile,collections
from shapely.geometry import shape
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);A=W/'brooklyn-webgis';D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
# Reconcile source properties/geometries with publication (only intentional added polygon count)
for srcname,outname,layer in [('nta_brooklyn.gpkg','neighborhoods','nta_brooklyn'),('schools_brooklyn.gpkg','schools','schools_brooklyn')]:
 fc=json.loads((A/'data'/f'{outname}.geojson').read_text())
 with fiona.open(D/srcname,layer=layer) as src:
  originals=list(src)
 assert len(fc['features'])==len(originals)
 out_by_id={f['id']:f for f in fc['features']}
 for old in originals:
  key=old['properties'].get('nta2020') if outname=='neighborhoods' else old['properties'].get('ATS')
  new=out_by_id[key]
  for k,v in dict(old['properties']).items(): assert new['properties'][k]==v, (outname,key,k)
  assert shape(new['geometry']).equals(shape(old['geometry'])),(outname,key,'geom')
print('source-to-output properties/geometries reconciled')
# Ensure metadata bbox matches source layer bounds exactly
srv=subprocess.Popen([sys.executable,str(A/'serve.py')],cwd=A,env={**os.environ,'PORT':'8768'},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 base='http://127.0.0.1:8768'
 for i in range(30):
  try:
   with urllib.request.urlopen(base+'/api/collections') as r: meta=json.load(r)
   break
  except Exception: time.sleep(.1)
 else: raise RuntimeError('service startup failed')
 lookup={x['id']:x for x in meta['collections']}
 for id,source,bounds in [('neighborhoods','nta_brooklyn.gpkg',[-74.04189643110396,40.56952999448685,-73.83355923814358,40.73912795363713]),('schools','schools_brooklyn.gpkg',[-74.0381030003599,40.5740289997897,-73.8629609999692,40.7269700002953])]:
  assert lookup[id]['extent']['spatial']['bbox'][0]==bounds
  with fiona.open(D/source) as src: assert list(src.bounds)==bounds
 for id,n in [('neighborhoods',69),('schools',600)]:
  with urllib.request.urlopen(base+f'/api/collections/{id}/items') as r:
   assert r.headers.get_content_type()=='application/geo+json'; fc=json.load(r); assert len(fc['features'])==n
 req=urllib.request.Request(base+'/api/collections/schools/items',data=b'x',method='POST')
 try:urllib.request.urlopen(req)
 except urllib.error.HTTPError as e: assert e.code==405
 else:raise AssertionError('POST accepted')
 with urllib.request.urlopen(base+'/api/collections/schools/items?bbox=-74,40.6,-73.9,40.7') as r: assert 0<len(json.load(r)['features'])<600
 print('final API check passed; metadata extents exact to source bounds')
finally:srv.terminate();srv.wait(timeout=5)
with zipfile.ZipFile(W/'brooklyn-webgis.zip') as z: assert z.testzip() is None; print('package check passed,',len(z.namelist()),'files')
