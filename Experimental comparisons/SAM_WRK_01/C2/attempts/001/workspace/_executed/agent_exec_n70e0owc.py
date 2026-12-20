import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True,env=os.environ.copy(),timeout=180)
print(r.stdout); print('stderr:',r.stderr[:3000]); print('exit',r.returncode)
