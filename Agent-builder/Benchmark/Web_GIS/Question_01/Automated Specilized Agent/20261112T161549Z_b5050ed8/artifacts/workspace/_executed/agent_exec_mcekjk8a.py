from pathlib import Path
import os,re,json
from bs4 import BeautifulSoup
W=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_explorer'
soup=BeautifulSoup((W/'index.html').read_text(), 'html.parser')
print('HTML title',soup.title.text,'svg',soup.svg.get('role'),'scripts',len(soup.find_all('script')),'focusable interactive controls',len(soup.select('button,input,select')))
css=soup.style.get_text()
for selector in ['.school-dot{','.park-shape:focus-visible{','.school-dot:focus-visible{']:
 i=css.find(selector);print(selector,css[i:i+200] if i>=0 else 'MISSING')
# GeoJSON integrity, properties, expected stats, geographic coordinate/attribute consistency
for name,expected in [('parks.geojson',628),('schools.geojson',600),('neighborhoods.geojson',69)]:
 fc=json.loads((W/name).read_text());assert fc['type']=='FeatureCollection' and len(fc['features'])==expected
 print(name,len(fc['features']), 'fields',list(fc['features'][0]['properties']))
sch=json.loads((W/'schools.geojson').read_text())['features']
err=max(max(abs(f['geometry']['coordinates'][0]-f['properties']['longitude']),abs(f['geometry']['coordinates'][1]-f['properties']['latitude'])) for f in sch)
print('max difference geometry vs lon/lat attrs',err)
parks=json.loads((W/'parks.geojson').read_text())['features']
print('parks null areas',sum(f['properties']['acres'] is None for f in parks),'null addresses',sum(f['properties']['address'] is None for f in parks),'retired included?',any(f['properties'].get('retired') for f in parks))
# Check paths referenced in startup script, no external requests
h=(W/'index.html').read_text()
print('external URL refs',re.findall(r'https?://[^\s\"\']+',h)[:5])
print('local fetch refs',re.findall(r"'([^']+\.geojson)'",h))