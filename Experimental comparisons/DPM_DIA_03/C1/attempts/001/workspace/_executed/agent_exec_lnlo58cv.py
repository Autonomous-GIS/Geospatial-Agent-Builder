import os, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:2000])
if r.returncode==0:
 note=(w/'decision_note.md').read_text()
 import re,csv
 print('note words',len(re.findall(r"\b[\w’'-]+\b",note)))
 print('files',[(p.name,p.stat().st_size) for p in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])
 print('CSV head')
 print('\n'.join((w/'results.csv').read_text().splitlines()[:6]))
 print('note',note)
