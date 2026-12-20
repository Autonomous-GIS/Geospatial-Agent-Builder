from pathlib import Path
import os,json,re,subprocess,threading,http.server,socketserver,urllib.request,zipfile
W=Path(os.environ['AGENT_WORKSPACE'])
# Syntax-check the exact current inline JS in GJS (parse only, no DOM/browser execution).
html=(W/'index.html').read_text();js=re.search(r'<script>(.*?)</script>',html,re.S).group(1);(W/'_app_syntax_tmp.js').write_text(js)
checker=W/'_syntax_tmp.js';checker.write_text("const fs = imports.gi.Gio.File.new_for_path(ARGV[0]); const [ok, bytes] = fs.load_contents(null); new Function(new TextDecoder().decode(bytes)); print('JS syntax OK');\n")
p=subprocess.run(['/usr/bin/gjs',str(checker),str(W/'_app_syntax_tmp.js')],capture_output=True,text=True)
if p.returncode: raise RuntimeError(p.stderr)
# HTTP all assets
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
handler=lambda *args,**kwargs:Quiet(*args,directory=str(W),**kwargs)
srv=socketserver.TCPServer(('127.0.0.1',0),handler);threading.Thread(target=srv.serve_forever,daemon=True).start();port=srv.server_address[1]
need=['index.html','parks.geojson','schools.geojson','neighborhoods.geojson','park_nta_membership.json','school_nta_membership.json','nta_label_points.json']
res=[]
for name in need:
 with urllib.request.urlopen(f'http://127.0.0.1:{port}/{name}') as r:
  data=r.read();res.append({'file':name,'status':r.status,'bytes':len(data)})
  assert r.status==200
srv.shutdown()
# Verify app points to every expected local asset.
for name in ['parks.geojson','schools.geojson','neighborhoods.geojson','park_nta_membership.json','school_nta_membership.json','nta_label_points.json']:
 assert name in html or name.replace('.geojson','') in html
# Bundle only runtime and validation deliverables.
include=need+['README_explorer.md','evaluation_report.json']
zip_path=W/'brooklyn_park_school_explorer.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name in include:z.write(W/name,arcname=name)
for tmp in ['_app_syntax_tmp.js','_syntax_tmp.js']:(W/tmp).unlink(missing_ok=True)
print('syntax',p.returncode,'http',res,'zip bytes',zip_path.stat().st_size,'files',include)
