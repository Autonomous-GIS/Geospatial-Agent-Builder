from pathlib import Path
import os,re,json,subprocess,shutil,html as htmlmod
w=Path(os.environ['AGENT_WORKSPACE']); f=w/'brooklyn_park_school_explorer.html'; text=f.read_text()
# Parse embedded payload and check feature counts / coordinate ranges.
m=re.search(r'const DATA=(\{.*?\});\n\(function',text,re.S)
assert m, 'embedded DATA not found'
data=json.loads(m.group(1))
assert len(data['ntas']['features'])==69 and len(data['parks']['features'])==628 and len(data['schools']['features'])==600
assert sum(x['properties']['parks'] for x in data['ntas']['features'])==628
assert sum(x['properties']['schools'] for x in data['ntas']['features'])==600
# All school coordinates are longitude/latitude in expected NYC envelope.
for feat in data['schools']['features']:
 x,y=feat['geometry']['coordinates']; assert -74.1<x<-73.7 and 40.4<y<40.9
# Check IDs unique and each data feature has valid target NTA.
assert len({f['properties']['uid'] for f in data['parks']['features']})==628
assert len({f['properties']['uid'] for f in data['schools']['features']})==600
codes={f['properties']['code'] for f in data['ntas']['features']}
assert all(f['properties']['nta_code'] in codes for k in ('parks','schools') for f in data[k]['features'])
# Extract last inline script for syntax check.
scripts=re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',text,re.S)
js=scripts[-1]
node=shutil.which('node')
if node:
 p=w/'_syntax_check.js';p.write_text(js)
 r=subprocess.run([node,'--check',str(p)],capture_output=True,text=True)
 print('node syntax',r.returncode, r.stderr[:1000])
 assert r.returncode==0
else: print('Node unavailable; skipped JS syntax check')
print('HTML bytes',f.stat().st_size,'embedded GeoJSON counts',len(data['ntas']['features']),len(data['parks']['features']),len(data['schools']['features']))
print('bounds schools',min(x['geometry']['coordinates'][0] for x in data['schools']['features']),max(x['geometry']['coordinates'][0] for x in data['schools']['features']),min(x['geometry']['coordinates'][1] for x in data['schools']['features']),max(x['geometry']['coordinates'][1] for x in data['schools']['features']))
print('town range parks',min(x['properties']['parks'] for x in data['ntas']['features']),max(x['properties']['parks'] for x in data['ntas']['features']),'school range',min(x['properties']['schools'] for x in data['ntas']['features']),max(x['properties']['schools'] for x in data['ntas']['features']))
