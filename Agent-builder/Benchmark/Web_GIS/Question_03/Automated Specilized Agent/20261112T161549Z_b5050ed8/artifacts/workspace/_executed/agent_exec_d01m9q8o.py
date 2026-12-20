import urllib.request, pathlib, os
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); (W/'brooklyn-webgis/vendor').mkdir(parents=True,exist_ok=True)
for path in ['dist/leaflet.js','dist/leaflet.css']:
 url='https://unpkg.com/leaflet@1.9.4/'+path
 out=W/'brooklyn-webgis/vendor'/path.split('/')[-1]
 try:
  data=urllib.request.urlopen(url,timeout=20).read()
  out.write_bytes(data)
  print(path,len(data),'saved')
 except Exception as e: print(path,'FAILED',type(e).__name__,str(e))