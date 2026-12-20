import os, subprocess, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode, r.stdout, r.stderr[:4000])
if r.returncode==0:
 print('files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.name in ['analysis.py','results.csv','decision_note.md']])
 print((ws/'decision_note.md').read_text())
