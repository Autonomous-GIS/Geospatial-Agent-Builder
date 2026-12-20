import subprocess, os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode, r.stdout, r.stderr[:2000])
if r.returncode==0: print((ws/'decision_note.md').read_text())