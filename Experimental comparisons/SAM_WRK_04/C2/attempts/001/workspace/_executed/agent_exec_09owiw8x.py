import os, subprocess, sys
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True,env=os.environ.copy(),timeout=180)
print(r.returncode,r.stdout,r.stderr[:3000])
if r.returncode: raise RuntimeError('analysis failed')
print((W/'results.csv').read_text()[:2500])