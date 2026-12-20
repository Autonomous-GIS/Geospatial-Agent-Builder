import os,pathlib,json,zipfile
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);APP=W/'brooklyn-webgis'
r=json.loads((APP/'validation.json').read_text())
r.update({'head_options':'HEAD 200 and OPTIONS 204 (Allow: GET, HEAD, OPTIONS)','javascript_delimiter_check':'balanced braces/brackets/parentheses and closed strings/comments; no JS runtime available in environment','visual_browser_smoke_test':'not performed: installed Firefox requires unavailable snap runtime'})
(APP/'validation.json').write_text(json.dumps(r,indent=2))
zpath=W/'brooklyn-webgis.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for fp in APP.rglob('*'):
  if fp.is_file():z.write(fp,pathlib.Path('brooklyn-webgis')/fp.relative_to(APP))
print('package bytes',zpath.stat().st_size,'app files',len(list(APP.rglob('*'))))
print('files',[(p.name,p.stat().st_size) for p in APP.iterdir()])
