import os,json,re,collections,csv,subprocess,zipfile
from pathlib import Path
from bs4 import BeautifulSoup
D=Path(os.environ['AGENT_DATA_DIR']);W=Path(os.environ['AGENT_WORKSPACE'])
A=json.load(open(D/'web_service_features.geojson'))['features'];B=json.load(open(D/'web_map_features.geojson'))['features']
a={f['properties']['ATS']:f for f in A};b={f['properties']['ATS']:f for f in B}
shared=set(a)&set(b); svc=set(a)-set(b); mapo=set(b)-set(a)
assert len(shared)==106 and len(svc)==14 and len(mapo)==0
assert set(f['properties']['web_id'] for f in A)-set(f['properties']['web_id'] for f in B)=={'web_%04d'%i for i in range(0,120,9)}
assert all(a[k]['properties']==b[k]['properties'] and a[k]['geometry']==b[k]['geometry'] for k in shared)
out=json.load(open(W/'reconciled_school_records.geojson'))['features']; o={f['properties']['ATS']:f for f in out}
assert set(o)==set(a)|set(b)
assert all(o[k]['geometry']==(a.get(k) or b[k])['geometry'] for k in o)
assert all(o[k]['properties']['in_feature_service_snapshot']==(k in a) and o[k]['properties']['in_map_export_snapshot']==(k in b) for k in o)
# Verify app embedded object count and same records
text=(W/'brooklyn_school_explorer.html').read_text()
m=re.search(r'const DATA = (\[.*?\]);\nconst colors=',text,re.S); assert m
embedded=json.loads(m.group(1)); assert len(embedded)==120 and {d['ATS'] for d in embedded}==set(o)
# structural HTML and no external resources
soup=BeautifulSoup(text,'html.parser')
assert soup.html and soup.main and soup.find('svg',id='map') and soup.find('input',id='search')
external=[x for x in soup.find_all(['script','link','img']) if x.get('src',x.get('href','')).startswith(('http://','https://'))]
assert not external
# Syntax parse using available GJS runtime, without running DOM-dependent code
script=soup.find('script').string
r=subprocess.run(['gjs','-c','new Function('+json.dumps(script)+');'],capture_output=True,text=True)
assert r.returncode==0,r.stderr
print('VALIDATION PASS: IDs, subset and exact match comparison, union and flags, HTML embedding, no external resources, JS syntax')
print('omitted ATS:', ', '.join(sorted(svc)))
