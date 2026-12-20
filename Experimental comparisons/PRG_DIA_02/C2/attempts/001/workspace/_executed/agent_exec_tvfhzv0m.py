import os, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(w/'king_elevation.py')],capture_output=True,text=True,timeout=300)
print('return',p.returncode,'stdout',p.stdout[-2000:],'stderr',p.stderr[-4000:])