import subprocess,time,os,signal
from pathlib import Path
base=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_explorer'
server=subprocess.Popen(['python3','-m','http.server','18765'],cwd=base,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(.5)
try:
 import urllib.request
 r=urllib.request.urlopen('http://127.0.0.1:18765/',timeout=3)
 print('HTTP index',r.status,r.headers.get('Content-Type'),len(r.read()))
 for f in ['parks.geojson','schools.geojson','neighborhoods.geojson','metadata.json']:
  r=urllib.request.urlopen(f'http://127.0.0.1:18765/{f}',timeout=3)
  data=r.read();print(f,r.status,len(data),r.headers.get('Content-Type'))
 shot=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_explorer_preview.png'
 x=subprocess.run(['/usr/bin/firefox','--headless','--window-size','1440,1000','--screenshot',str(shot),'http://127.0.0.1:18765/'],capture_output=True,text=True,timeout=35)
 print('firefox return',x.returncode,'screenshot exists',shot.exists(),shot.stat().st_size if shot.exists() else None)
 print('firefox stderr',x.stderr[-500:])
except Exception as e:print('test error',type(e).__name__,str(e)[:300])
finally:
 server.terminate();server.wait(timeout=5)