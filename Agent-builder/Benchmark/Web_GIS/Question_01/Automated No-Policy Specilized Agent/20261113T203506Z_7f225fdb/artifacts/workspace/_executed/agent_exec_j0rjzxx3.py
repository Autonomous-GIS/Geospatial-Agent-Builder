import subprocess,os,time,socket
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
server=subprocess.Popen(['python','-m','http.server','8765','--bind','127.0.0.1','--directory',str(W)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(.5)
try:
 import urllib.request
 print('http index',urllib.request.urlopen('http://127.0.0.1:8765/').status)
 r=subprocess.run(['/usr/bin/firefox','--headless','--no-remote','--profile',str(W/'ffprofile'),'--window-size','1300,900','--screenshot',str(W/'browser_test.png'),'http://127.0.0.1:8765/'],capture_output=True,text=True,timeout=40)
 print('firefox rc',r.returncode,'screenshot exists',(W/'browser_test.png').exists(),'stdout',r.stdout[-300:],'stderr',r.stderr[-500:])
finally:
 server.terminate();server.wait(timeout=3)
