import os, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--data-dir',str(data),'--out-dir',str(w)],capture_output=True,text=True)
print('exit',r.returncode);print(r.stdout);print(r.stderr[:3000])