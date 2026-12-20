import os, subprocess, sys, csv
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stderr[-1000:]); print((w/'results.csv').read_text())