import os, subprocess,sys,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('status',r.returncode); print(r.stdout)
if r.returncode: print(r.stderr)
print('\nCSV\n',(ws/'map_data.csv').read_text())
print('note words',len((ws/'decision_note.md').read_text().split()))
print('deliverables',[(f.name,f.stat().st_size) for f in [ws/'map.png',ws/'map_data.csv',ws/'decision_note.md',ws/'analysis.py']])