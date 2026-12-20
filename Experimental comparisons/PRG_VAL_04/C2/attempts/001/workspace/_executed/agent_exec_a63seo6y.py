import os,sys,subprocess,csv
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
for f in ['analysis.py','results.csv','decision_note.md']:
 p=ws/f
 print(f, p.exists(), p.stat().st_size if p.exists() else None)
r=subprocess.run([sys.executable,str(ws/'analysis.py'),'--data-dir',str(data),'--output-dir',str(ws)],capture_output=True,text=True)
print('rerun',r.returncode, r.stdout.strip(), r.stderr.strip())
with (ws/'results.csv').open() as f: rows=list(csv.DictReader(f))
print('csv rows',len(rows),'methods',[x['method'] for x in rows], 'rates',[x['rate_percent'] for x in rows])
note=(ws/'decision_note.md').read_text()
print('note words',len(note.split()), 'text bytes',len(note))