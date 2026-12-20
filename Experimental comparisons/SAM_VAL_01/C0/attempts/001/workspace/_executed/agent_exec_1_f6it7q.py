import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],text=True,capture_output=True)
print('exit',r.returncode); print(r.stdout); print(r.stderr)
for n in ['association_checks.csv','decision_note.md']:
 p=ws/n; print(n,p.exists(),p.stat().st_size)
 if n.endswith('.csv'): print(p.read_text())
 else:
  txt=p.read_text(); print('word count',len(txt.split())); print(txt)
