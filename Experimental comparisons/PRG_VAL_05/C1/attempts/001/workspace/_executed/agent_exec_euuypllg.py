import os, subprocess, sys, time
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
t=time.time()
r=subprocess.run([sys.executable,str(w/'analysis.py')],cwd=w,capture_output=True,text=True,timeout=600)
print('elapsed_s',round(time.time()-t,2),'exit',r.returncode)
print('stdout',r.stdout[-5000:]); print('stderr',r.stderr[-3000:])