import json,os,re,subprocess,tempfile
from pathlib import Path
from shapely.geometry import shape
W=Path(os.environ['AGENT_WORKSPACE'])
for name,n in [('parks.geojson',628),('schools.geojson',600),('neighborhoods.geojson',69)]:
 d=json.loads((W/name).read_text()); assert d['type']=='FeatureCollection' and len(d['features'])==n
 bad=sum(not shape(f['geometry']).is_valid for f in d['features'])
 types={f['geometry']['type'] for f in d['features']}
 print(name,'features=',len(d['features']),'invalid=',bad,'geometry types=',types)
# Make sure coordinate values are plausible WGS84, and app assets referenced
for name in ['parks.geojson','schools.geojson','neighborhoods.geojson']:
 d=json.loads((W/name).read_text())
 print(name,'bytes', (W/name).stat().st_size)
html=(W/'index.html').read_text()
js=re.findall(r'<script>(.*?)</script>',html,re.S)
print('inline scripts',len(js),'external resources', re.findall(r'(?:src|href)="(https?://[^\"]+)',html)[:4])
if shutil:=__import__('shutil').which('node'):
 f=W/'_check.js';f.write_text(js[-1]);r=subprocess.run([shutil,'--check',str(f)],capture_output=True,text=True);print('node syntax',r.returncode,r.stderr[:300]);f.unlink()
print('asset refs',[n for n in ['parks.geojson','schools.geojson','neighborhoods.geojson'] if f"./{n}" in html])