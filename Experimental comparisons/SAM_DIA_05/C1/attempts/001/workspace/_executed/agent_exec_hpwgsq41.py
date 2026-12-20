import os, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True,timeout=600)
print('status',r.returncode,'stdout',r.stdout[-6500:],'stderr',r.stderr[-3000:])