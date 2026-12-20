import os, sys, subprocess, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],env=os.environ.copy(),text=True,capture_output=True,check=True)
print(r.stdout[:400], 'exit',r.returncode)
