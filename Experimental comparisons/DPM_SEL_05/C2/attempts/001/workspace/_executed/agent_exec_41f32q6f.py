import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-3000:])