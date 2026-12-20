from pathlib import Path
import os,json,re,zipfile,html as htmlmod
W=Path(os.environ['AGENT_WORKSPACE']); app=W/'brooklyn_explorer'
base=(app/'index.html').read_text(encoding='utf-8')
blobs={k:(app/f'{k}.geojson').read_text(encoding='utf-8') for k in ('parks','schools','neighborhoods')}
# Insert inert JSON data blocks before the executable app script.
inline='\n'.join(f'<script id="data-{k}" type="application/json">{v.replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")}</script>' for k,v in blobs.items())
standalone=base.replace('<script>\n(()=>{',inline+'\n<script>\n(()=>{',1)
old="async function init(){try{let [pa,sc,na]=await Promise.all(['parks.geojson','schools.geojson','neighborhoods.geojson'].map(x=>fetch(x).then(r=>{if(!r.ok)throw Error(`Could not load ${x} (${r.status})`);return r.json()})));parks=pa.features;schools=sc.features;ntas=na.features;"
new="async function init(){try{let pa=JSON.parse(document.getElementById('data-parks').textContent),sc=JSON.parse(document.getElementById('data-schools').textContent),na=JSON.parse(document.getElementById('data-neighborhoods').textContent);parks=pa.features;schools=sc.features;ntas=na.features;"
assert old in standalone
standalone=standalone.replace(old,new)
standalone=standalone.replace("Start the included local server and open the page through <code>http://localhost</code>; browsers block local data fetches from a file URL.","If the embedded data does not load, use the included local-server version and README.")
(app/'Brooklyn_explorer_offline.html').write_text(standalone,encoding='utf-8')
# Verify data payloads are safe to parse from inert script bodies.
from bs4 import BeautifulSoup
soup=BeautifulSoup(standalone,'html.parser')
for k in blobs:
 d=json.loads(soup.find(id='data-'+k).string)
 print(k,len(d['features']))
print('standalone size',len(standalone))
# package complete folder
zip_path=W/'brooklyn_parks_public_schools_explorer.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for f in sorted(app.iterdir()):
  z.write(f,Path('brooklyn_explorer')/f.name)
print('zip',zip_path.stat().st_size)
