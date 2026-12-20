import subprocess, pathlib, os
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run(['/usr/bin/firefox','--headless','--no-remote','--screenshot',str(W/'app_smoke.png'),'--window-size','1400,1000','http://127.0.0.1:8765/'],capture_output=True,text=True,timeout=45)
print('exit',p.returncode,'screenshot', (W/'app_smoke.png').exists(), 'stdout',p.stdout[-500:],'stderr',p.stderr[-1200:])