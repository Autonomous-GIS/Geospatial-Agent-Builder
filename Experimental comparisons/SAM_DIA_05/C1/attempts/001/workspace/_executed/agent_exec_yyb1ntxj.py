import os, subprocess,sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True,timeout=600)
print(r.returncode,r.stdout[-3000:],r.stderr[-2000:])