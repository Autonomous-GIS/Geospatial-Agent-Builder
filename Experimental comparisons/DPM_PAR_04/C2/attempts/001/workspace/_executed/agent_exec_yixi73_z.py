import os,subprocess,sys,csv,json,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,p.stdout,p.stderr)
with open(ws/'results.csv',newline='') as f: rows=list(csv.DictReader(f))
print('raw rows',rows)
print('note words',len((ws/'decision_note.md').read_text().split()))
