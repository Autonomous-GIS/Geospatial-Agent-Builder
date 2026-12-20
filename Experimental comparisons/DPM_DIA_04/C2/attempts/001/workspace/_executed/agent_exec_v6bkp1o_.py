import os, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True,env=os.environ.copy(),timeout=180)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:3000])
for name in ['results.csv','decision_note.md','analysis.py']:
 p=w/name; print(name,p.exists(),p.stat().st_size if p.exists() else None)
