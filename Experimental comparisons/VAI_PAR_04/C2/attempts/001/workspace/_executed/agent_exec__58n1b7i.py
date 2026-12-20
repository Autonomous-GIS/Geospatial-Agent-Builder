import os, subprocess, sys
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True,env=os.environ.copy())
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr)
for name in ['denominator_check.csv','decision_note.md']:
 p=W/name
 print('\n---',name,'---\n',p.read_text()[:4000] if p.exists() else 'MISSING')
