import urllib.request
urls={'leaflet.js':'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.js','leaflet.css':'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.css'}
from pathlib import Path
p=Path(__import__('os').environ['AGENT_WORKSPACE'])/'brooklyn_explorer'
for name,url in urls.items():
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  data=urllib.request.urlopen(req,timeout=15).read()
  (p/name).write_bytes(data)
  print(name,len(data),'downloaded')
 except Exception as e: print(name,type(e).__name__,str(e)[:200])