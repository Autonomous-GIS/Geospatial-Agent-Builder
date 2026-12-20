import os,pathlib,json,subprocess,re,sys,time,urllib.request,urllib.error,socket,collections
from shapely.geometry import shape
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); APP=W/'brooklyn-webgis'
# Validate GeoJSON outputs and reconciliation
out={}
for nm,expected in [('neighborhoods',69),('schools',600)]:
 fc=json.loads((APP/'data'/f'{nm}.geojson').read_text())
 assert fc['type']=='FeatureCollection' and len(fc['features'])==expected
 assert all(f['geometry'] for f in fc['features'])
 out[nm]=fc['features']
assert len({f['properties']['nta2020'] for f in out['neighborhoods']})==69
assert len({f['properties']['ATS'] for f in out['schools']})==600
assert sum(f['properties']['school_record_count'] for f in out['neighborhoods'])==600
# point count in output, exact coordinates and containment
polys=[shape(f['geometry']) for f in out['neighborhoods']]
point_shapes=[shape(f['geometry']) for f in out['schools']]
assert all(sum(poly.covers(pt) for poly in polys)==1 for pt in point_shapes)
assert len({tuple(f['geometry']['coordinates']) for f in out['schools']})==420
# JS parse
html=(APP/'index.html').read_text(); js=re.search(r'<script>(.*?)</script>',html,re.S).group(1)
jsfile=W/'_check_map.js';jsfile.write_text(js)
node=subprocess.run(['node','--check',str(jsfile)],capture_output=True,text=True) if shutil.which('node') else None
print('node check', node.returncode if node else 'node unavailable', node.stderr[:500] if node else '')
# Start service, validate routes and read-only methods
port=8765
proc=subprocess.Popen([sys.executable,str(APP/'serve.py')],cwd=APP,env={**os.environ,'PORT':str(port)},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
try:
 base=f'http://127.0.0.1:{port}'
 for _ in range(40):
  try:
   with urllib.request.urlopen(base+'/api/collections',timeout=.5) as r: collections_json=json.load(r); break
  except Exception: time.sleep(.1)
 else: raise RuntimeError('server failed startup')
 assert len(collections_json['collections'])==2
 for nm,n in [('neighborhoods',69),('schools',600)]:
  with urllib.request.urlopen(f'{base}/api/collections/{nm}/items') as r:
   assert r.headers.get_content_type()=='application/geo+json'; fc=json.load(r); assert len(fc['features'])==n
 with urllib.request.urlopen(f'{base}/api/collections/schools/items?bbox=-74,40.6,-73.9,40.7') as r: clipped=json.load(r)
 assert len(clipped['features'])<600 and len(clipped['features'])>0
 try: urllib.request.urlopen(f'{base}/api/collections/schools/items?bbox=1,2,1,3')
 except urllib.error.HTTPError as e: assert e.code==400
 else: raise AssertionError('invalid bbox did not fail')
 req=urllib.request.Request(base+'/api/collections/schools/items',data=b'{}',method='POST',headers={'Content-Type':'application/json'})
 try: urllib.request.urlopen(req)
 except urllib.error.HTTPError as e: assert e.code==405 and 'GET' in e.headers.get('Allow','')
 else: raise AssertionError('write method was not rejected')
 with urllib.request.urlopen(base+'/') as r: assert 'Brooklyn neighborhoods' in r.read().decode()
 print('API checks passed; bbox features',len(clipped['features']),'read-only POST=405')
finally:
 proc.terminate(); proc.wait(timeout=5)
# write concise test report
report={'geojson_counts':{'neighborhoods':69,'schools':600},'unique_nta_codes':69,'unique_school_ATS':600,'unique_school_coordinates':420,'school_point_within_exactly_one_nta':600,'derived_polygon_counts_sum':600,'api_routes':'collection metadata and both GeoJSON item endpoints pass','bbox_filter':'passed (feature bounding-box intersects)','invalid_bbox':'400','write_method':'POST rejected with 405','html':'served successfully','javascript_syntax':'passed' if node and node.returncode==0 else ('not checked: node unavailable' if not node else 'failed')}
(APP/'validation.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
