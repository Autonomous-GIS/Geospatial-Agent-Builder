import subprocess, os, time, socket, signal
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
port=8765
server=subprocess.Popen(['python','-m','http.server',str(port),'--bind','127.0.0.1'],cwd=w,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1)
out=w/'explorer_smoke.png'
try:
 r=subprocess.run(['/usr/bin/firefox','--headless','--screenshot',str(out),f'http://127.0.0.1:{port}/brooklyn_park_school_explorer.html'],capture_output=True,text=True,timeout=45)
 print('firefox rc',r.returncode,'shot exists',out.exists(), 'bytes',out.stat().st_size if out.exists() else None)
 print('stderr',r.stderr[-700:])
except Exception as e: print(type(e).__name__,e)
finally:
 server.terminate(); server.wait(timeout=5)
