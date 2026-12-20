from pathlib import Path
import os,json,zipfile
from bs4 import BeautifulSoup
W=Path(os.environ['AGENT_WORKSPACE']);A=W/'brooklyn_explorer'
for fname in ['index.html','Brooklyn_explorer_offline.html']:
 s=BeautifulSoup((A/fname).read_text(), 'html.parser')
 print(fname,'title',s.title.text,'svg',bool(s.svg),'search',bool(s.find(id='search')),'details',bool(s.find(id='details')),'school caveat in source', 'Public-school designation follows the supplied file' in (A/fname).read_text())
 if 'offline' in fname:
  for k,n in [('parks',628),('schools',600),('neighborhoods',69)]:
   d=json.loads(s.find(id='data-'+k).string); assert len(d['features'])==n
with zipfile.ZipFile(W/'brooklyn_parks_public_schools_explorer.zip') as z:
 print('zip',z.testzip(),len(z.namelist()),'standalone present',any(x.endswith('Brooklyn_explorer_offline.html') for x in z.namelist()))
print('README caveat', 'uniform row-level' in (A/'README.md').read_text())
print('metadata date',json.loads((A/'metadata.json').read_text())['observation_or_update_dates'])
print('final',[(x.name,x.stat().st_size) for x in [A/'Brooklyn_explorer_offline.html',W/'brooklyn_parks_public_schools_explorer.zip']])