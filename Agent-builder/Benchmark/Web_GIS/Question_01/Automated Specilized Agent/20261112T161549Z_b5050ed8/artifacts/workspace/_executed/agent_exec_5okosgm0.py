from pathlib import Path
import os,json,zipfile
W=Path(os.environ['AGENT_WORKSPACE']); A=W/'brooklyn_explorer'
# Correct date provenance language: source GPKGs include uniform row timestamps, not verified dataset snapshot dates.
for name in ['index.html','Brooklyn_explorer_offline.html']:
 p=A/name;s=p.read_text()
 s=s.replace('Source record dates are not supplied.','Input files provide no verified common as-of date; park acquisition dates are shown as recorded.')
 p.write_text(s,encoding='utf-8')
readme=(A/'README.md').read_text()
readme=readme.replace('The dataset observation/update dates and authoritative source URLs were not present in the supplied files, so they are marked unknown rather than inferred from file metadata.', 'The supplied GeoPackages do not establish a verified common dataset observation/as-of date or authoritative source URLs. The parks and neighborhood files contain uniform row-level `:created_at`/`:updated_at` timestamps (parks: 2026-10-16 13:05:07.827 UTC; neighborhoods: 2026-11-02 19:20:20.395 UTC); these are retained only as source-row metadata evidence and are not asserted as observation dates. The school file has no date field. Park acquisition dates are an attribute and are displayed as recorded.')
(A/'README.md').write_text(readme,encoding='utf-8')
meta=json.loads((A/'metadata.json').read_text())
meta['observation_or_update_dates']='No verified common dataset observation/as-of date. Source row metadata: park GeoPackage :created_at and :updated_at are 2026-10-16 13:05:07.827 UTC for every row; NTA file values are 2026-11-02 19:20:20.395 UTC for every row. These are not treated as verified dataset observation dates. Schools have no date field. Park acquisitiondate is a feature attribute, not a snapshot date.'
meta['source_row_timestamp_evidence']={'parks':{'created_at_utc':'2026-10-16T13:05:07.827Z','updated_at_utc':'2026-10-16T13:05:07.827Z','uniform_for_all_source_rows':True},'neighborhoods':{'created_at_utc':'2026-11-02T19:20:20.395Z','updated_at_utc':'2026-11-02T19:20:20.395Z','uniform_for_all_source_rows':True},'schools':'No source date fields identified.'}
(A/'metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
# Regenerate inline single file from refreshed local index + data.
base=(A/'index.html').read_text(encoding='utf-8')
parts=[]
for k in ('parks','schools','neighborhoods'):
 v=(A/f'{k}.geojson').read_text(encoding='utf-8')
 safe=v.replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
 parts.append(f'<script id="data-{k}" type="application/json">{safe}</script>')
standalone=base.replace('<script>\n(()=>{','\n'.join(parts)+'\n<script>\n(()=>{',1)
old="async function init(){try{let [pa,sc,na]=await Promise.all(['parks.geojson','schools.geojson','neighborhoods.geojson'].map(x=>fetch(x).then(r=>{if(!r.ok)throw Error(`Could not load ${x} (${r.status})`);return r.json()})));parks=pa.features;schools=sc.features;ntas=na.features;"
new="async function init(){try{let pa=JSON.parse(document.getElementById('data-parks').textContent),sc=JSON.parse(document.getElementById('data-schools').textContent),na=JSON.parse(document.getElementById('data-neighborhoods').textContent);parks=pa.features;schools=sc.features;ntas=na.features;"
assert old in standalone
standalone=standalone.replace(old,new)
standalone=standalone.replace('Start the included local server and open the page through <code>http://localhost</code>; browsers block local data fetches from a file URL.','If the embedded data does not load, use the included local-server version and README.')
(A/'Brooklyn_explorer_offline.html').write_text(standalone,encoding='utf-8')
# Repack
zp=W/'brooklyn_parks_public_schools_explorer.zip'
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for f in sorted(A.iterdir()):z.write(f,Path('brooklyn_explorer')/f.name)
print('updated readme metadata UI standalone and zip',zp.stat().st_size)