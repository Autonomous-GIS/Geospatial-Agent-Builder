import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[-2000:])
print('note words',len((ws/'decision_note.md').read_text().split()))