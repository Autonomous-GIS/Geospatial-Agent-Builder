import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode); print(p.stdout); print(p.stderr)
