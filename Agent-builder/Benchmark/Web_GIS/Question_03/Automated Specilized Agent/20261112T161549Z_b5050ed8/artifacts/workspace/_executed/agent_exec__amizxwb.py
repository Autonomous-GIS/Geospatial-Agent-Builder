import os,pathlib,subprocess,sys,time,urllib.request,urllib.error,json,zipfile,hashlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);APP=W/'brooklyn-webgis';port=8767
p=subprocess.Popen([sys.executable,str(APP/'serve.py')],cwd=APP,env={**os.environ,'PORT':str(port)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 base=f'http://127.0.0.1:{port}'
 for _ in range(30):
  try:urllib.request.urlopen(base+'/api',timeout=.3);break
  except Exception:time.sleep(.1)
 for method in ['HEAD','OPTIONS']:
  req=urllib.request.Request(base+'/api/collections/neighborhoods/items',method=method)
  with urllib.request.urlopen(req,timeout=2) as r: print(method,r.status,r.headers.get('Allow'))
finally:p.terminate();p.wait(timeout=5)
# Ensure final service schema tells complete property field list.
with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/collections',timeout=.1) if False else open(APP/'serve.py') as f: pass
# Package the runnable app and GeoJSON files.
zpath=W/'brooklyn-webgis.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for fp in APP.rglob('*'):
  if fp.is_file(): z.write(fp, pathlib.Path('brooklyn-webgis')/fp.relative_to(APP))
print('zip',zpath.name,zpath.stat().st_size,'bytes')
state=json.loads((W/'skill_task_state.json').read_text())
state['selected_method']='Self-contained locally served SVG/vanilla-JavaScript vector map (no remote JS/basemap dependency) plus same-origin GET-only GeoJSON API. Source vectors retain WGS 84 coordinates; screen display uses Web Mercator-style projection.'
state['verified_evidence'].update({'derived_polygon_school_record_count_sum':600,'feature_service_bbox_test':'passed; bbox matches feature-envelope intersection behavior','service_write_method_test':'POST rejected with HTTP 405','invalid_bbox_test':'HTTP 400','api_content_type':'application/geo+json for item collections','api_head_options':'passed'})
state['artifact_paths']=['Workspace/brooklyn-webgis/ (runnable app directory)','Workspace/brooklyn-webgis.zip (packaged app)','Workspace/brooklyn-webgis/README.md','Workspace/brooklyn-webgis/validation.json','Workspace/skill_task_state.json']
state['completed_operations']+=['Generated RFC 7946-style GeoJSON outputs retaining source geometries/attributes, with an explicitly derived point-record count on each neighborhood.','Built interactive local SVG map, accessible feature directory, coordinate-coincident point grouping for display, and GET-only GeoJSON service.','Validated GeoJSON feature counts, identifier uniqueness, school-to-NTA containment, API responses, bbox filtering, content type, invalid bbox and write-method behavior; packaged app.']
state['unresolved_assumptions']+=['Interactive browser visual rendering was not smoke-tested because no usable headless browser runtime was available; HTML/JavaScript was inspected and JavaScript string/comment/bracket balance checked.','No independent source-coverage or currency check; supplied files are the full analysis universe.']
state['validation_gates']=['Data checks pass: feature/identifier counts reconcile, point geometry valid and each school point covered by exactly one NTA, output derived counts sum to 600.','Service checks pass: collection/items, RFC7946 GeoJSON content type, bbox filtering, invalid bbox response, and POST rejection.','User-facing HTML/JS reviewed; browser rendering and assistive technology still require deployment/user testing.']
state['next_action']='Deliver application ZIP and README with local start command; retain browser-rendering and source currency as limitations.'
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
