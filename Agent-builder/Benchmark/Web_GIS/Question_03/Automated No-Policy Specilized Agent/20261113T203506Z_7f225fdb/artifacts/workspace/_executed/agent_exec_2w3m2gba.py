import subprocess,sys,time,urllib.request,urllib.error,json,socket,os
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_school_map'
sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
p=subprocess.Popen([sys.executable,str(out/'server.py'),'--port',str(port)],cwd=out,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 for _ in range(40):
  try:
   with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/coverage.json') as r: meta=json.load(r); break
  except Exception: time.sleep(.1)
 checks={}
 for path in ['/','/api/neighborhoods.geojson','/api/schools.geojson','/api/coverage']:
  with urllib.request.urlopen(f'http://127.0.0.1:{port}{path}') as r:
   body=r.read(); checks[path]={'status':r.status,'bytes':len(body),'content_type':r.headers.get('Content-Type')}
   if 'neighborhoods' in path: checks[path]['features']=len(json.loads(body)['features'])
   if 'schools.geojson' in path: checks[path]['features']=len(json.loads(body)['features'])
 req=urllib.request.Request(f'http://127.0.0.1:{port}/api/schools.geojson',data=b'{}',method='POST')
 try: urllib.request.urlopen(req)
 except urllib.error.HTTPError as e: checks['POST']={'status':e.code}
 print(json.dumps({'checks':checks,'metadata_counts':[meta['neighborhood_count'],meta['school_count']]},indent=2))
finally:
 p.terminate();p.wait(timeout=5)
