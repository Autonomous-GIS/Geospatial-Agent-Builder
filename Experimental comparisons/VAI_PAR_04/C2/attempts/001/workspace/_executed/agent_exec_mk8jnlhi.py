import os,subprocess,sys,csv
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True,env=os.environ.copy())
print(r.returncode,r.stdout,r.stderr)
if r.returncode==0:
 print((W/'denominator_check.csv').read_text())
 note=(W/'decision_note.md').read_text(); print(note); print('words',len(note.split()))
