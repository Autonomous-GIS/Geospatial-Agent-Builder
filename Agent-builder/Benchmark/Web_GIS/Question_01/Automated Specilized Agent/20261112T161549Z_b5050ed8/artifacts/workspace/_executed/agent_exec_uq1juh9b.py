from pathlib import Path
import os,json,zipfile
from bs4 import BeautifulSoup
W=Path(os.environ['AGENT_WORKSPACE']);A=W/'brooklyn_explorer'
for fname in ['index.html','Brooklyn_explorer_offline.html']:
 s=BeautifulSoup((A/fname).read_text(), 'html.parser')
 assert s.title and s.svg and s.find(id='search') and s.find(id='details')
 if 'offline' in fname:
  for k,n in [('parks',628),('schools',600),('neighborhoods',69)]:assert len(json.loads(s.find(id='data-'+k).string)['features'])==n
  assert 'Public-school designation follows the supplied file' in s.get_text()
print('final html and inline data passed')
with zipfile.ZipFile(W/'brooklyn_parks_public_schools_explorer.zip') as z:
 assert z.testzip() is None
 print('zip file count',len(z.namelist()),'standalone present',any(x.endswith('Brooklyn_explorer_offline.html') for x in z.namelist()))
print('README caveat', 'uniform row-level' in (A/'README.md').read_text())
print('metadata date',json.loads((A/'metadata.json').read_text())['observation_or_update_dates'])
print('final files',[(x.name,x.stat().st_size) for x in [A/'Brooklyn_explorer_offline.html',W/'brooklyn_parks_public_schools_explorer.zip']])