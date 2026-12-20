import os, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--data-dir',str(d),'--out-dir',str(w)],capture_output=True,text=True)
print('exit',r.returncode);print(r.stdout);print('stderr',r.stderr[-4000:])