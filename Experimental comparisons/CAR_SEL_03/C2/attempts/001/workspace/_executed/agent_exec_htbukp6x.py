import os,subprocess,sys
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode); print(r.stdout); print(r.stderr[-3000:])