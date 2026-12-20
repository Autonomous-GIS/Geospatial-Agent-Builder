import os,json,zipfile,urllib.request,subprocess,time
from pathlib import Path
import geopandas as gpd
from shapely.geometry import shape
from shapely.ops import unary_union
from bs4 import BeautifulSoup
W=Path(os.environ['AGENT_WORKSPACE']); A=W/'brooklyn_explorer'; D=Path(os.environ['AGENT_DATA_DIR'])
# Read-back/export integrity and spatial gate checks
pj=json.loads((A/'parks.geojson').read_text());sj=json.loads((A/'schools.geojson').read_text());nj=json.loads((A/'neighborhoods.geojson').read_text())
assert len(pj['features'])==628 and len(sj['features'])==600 and len(nj['features'])==69
assert all(shape(f['geometry']).is_valid for f in pj['features'])
ntageom=unary_union([shape(f['geometry']) for f in nj['features']])
assert all(ntageom.covers(shape(f['geometry'])) for f in sj['features'])
assert all(shape(f['geometry']).intersects(ntageom) for f in pj['features'])
assert len({f['properties']['property_id'] for f in pj['features']})==628
assert len({f['properties']['ats_id'] for f in sj['features']})==600
err=max(max(abs(f['geometry']['coordinates'][0]-f['properties']['longitude']),abs(f['geometry']['coordinates'][1]-f['properties']['latitude'])) for f in sj['features'])
assert err<1e-8
print('GeoJSON read-back checks passed; counts 628/600/69; valid parks 628; school-in-neighborhood coverage 600; max school coord attr delta',err)
# HTML structures and standalone payloads
for fname in ['index.html','Brooklyn_explorer_offline.html']:
 soup=BeautifulSoup((A/fname).read_text(), 'html.parser')
 assert soup.title and soup.find('svg') and soup.find(id='results')
 assert soup.find(id='search') and soup.find(id='details')
 if 'offline' in fname:
  assert not soup.find(src=True)
  for kind,n in [('parks',628),('schools',600),('neighborhoods',69)]: assert len(json.loads(soup.find(id='data-'+kind).string)['features'])==n
print('HTML structures and embedded standalone data parsed successfully')
# Actual local HTTP responses for the server version
server=subprocess.Popen(['python3','-m','http.server','18766'],cwd=A,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(.4)
 for f in ['index.html','parks.geojson','schools.geojson','neighborhoods.geojson','Brooklyn_explorer_offline.html']:
  with urllib.request.urlopen('http://127.0.0.1:18766/'+f,timeout=4) as r:
   body=r.read();assert r.status==200;print(f,r.status,len(body))
finally:
 server.terminate();server.wait(timeout=5)
# Archive check
with zipfile.ZipFile(W/'brooklyn_parks_public_schools_explorer.zip') as z:
 bad=z.testzip();print('archive test',bad,'files',len(z.namelist()));assert bad is None
