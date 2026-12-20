from pathlib import Path
import os,json,zipfile
W=Path(os.environ['AGENT_WORKSPACE']);A=W/'brooklyn_explorer'
# State school status limitation explicitly; the source has no school-type/status attributes.
p=A/'index.html';s=p.read_text()
s=s.replace('Location and identifier data only; grade levels, enrollment, and operating status are not included here.', 'Location and identifier data only. Public-school designation follows the supplied file; no school-type, grade, enrollment, or operating-status field is included.')
p.write_text(s)
r=A/'README.md';t=r.read_text()
t=t.replace('These are location records, not enrollment or student-population data; grades and operating status are not provided.', 'These are location records, not enrollment or student-population data; grades and operating status are not provided. Public-school designation is inherited from the supplied file description; no type/status field independently verifies it.')
r.write_text(t)
m=A/'metadata.json';meta=json.loads(m.read_text())
meta['feature_definitions']['schools']='600 supplied Brooklyn school-location points; attributes are name, ATS/building/location codes, geographic district, and coordinates. Public-school designation follows the supplied file description and is not independently encoded as a type/status field.'
meta['limitations']=[x for x in meta['limitations'] if 'School point records' not in x]
meta['limitations'].append('School public designation follows supplied file description; no explicit school-type or operating-status field is available for independent verification.')
m.write_text(json.dumps(meta,indent=2))
# Regenerate standalone file.
base=p.read_text(encoding='utf-8');parts=[]
for k in ('parks','schools','neighborhoods'):
 v=(A/f'{k}.geojson').read_text(encoding='utf-8');safe=v.replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026');parts.append(f'<script id="data-{k}" type="application/json">{safe}</script>')
standalone=base.replace('<script>\n(()=>{','\n'.join(parts)+'\n<script>\n(()=>{',1)
old="async function init(){try{let [pa,sc,na]=await Promise.all(['parks.geojson','schools.geojson','neighborhoods.geojson'].map(x=>fetch(x).then(r=>{if(!r.ok)throw Error(`Could not load ${x} (${r.status})`);return r.json()})));parks=pa.features;schools=sc.features;ntas=na.features;"
new="async function init(){try{let pa=JSON.parse(document.getElementById('data-parks').textContent),sc=JSON.parse(document.getElementById('data-schools').textContent),na=JSON.parse(document.getElementById('data-neighborhoods').textContent);parks=pa.features;schools=sc.features;ntas=na.features;"
assert old in standalone
standalone=standalone.replace(old,new).replace('Start the included local server and open the page through <code>http://localhost</code>; browsers block local data fetches from a file URL.','If the embedded data does not load, use the included local-server version and README.')
(A/'Brooklyn_explorer_offline.html').write_text(standalone,encoding='utf-8')
with zipfile.ZipFile(W/'brooklyn_parks_public_schools_explorer.zip','w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for f in sorted(A.iterdir()):z.write(f,Path('brooklyn_explorer')/f.name)
# task state revision
q=W/'skill_task_state.json';st=json.loads(q.read_text())
st['definitions']['schools']='600 points in supplied school-location file; represented as public-school locations per input/task description; source has no explicit school type/current status field.'
st['unresolved']=['No verified common dataset as-of date/original authoritative URLs; park and neighborhood inputs contain uniform row metadata timestamps but their meaning as observation dates is not established.','Park property public accessibility is not verified.','School public designation and current operating status are not independently field-verified.','Visual browser interaction/accessibility has not been tested in a browser or with assistive technology.']
q.write_text(json.dumps(st,indent=2))
print('updated and repackaged', (W/'brooklyn_parks_public_schools_explorer.zip').stat().st_size)