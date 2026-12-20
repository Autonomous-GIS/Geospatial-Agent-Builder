import os, subprocess, sys, csv, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--data-dir',str(d),'--out-dir',str(w)],capture_output=True,text=True)
print('exit',r.returncode); print(r.stdout); print('stderr tail',r.stderr[-250:])
rows=list(csv.DictReader((w/'results.csv').open()))
print('CSV rows',len(rows),'metrics',[x['metric'] for x in rows])
print('percentages',[float(x['developed_percent']) for x in rows])
print('note words',len((w/'decision_note.md').read_text().split()))
print('artifacts',[(x,(w/x).stat().st_size) for x in ['results.csv','decision_note.md','analysis.py']])