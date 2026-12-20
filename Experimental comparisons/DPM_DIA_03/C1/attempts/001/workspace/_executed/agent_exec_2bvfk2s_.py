import os, subprocess, sys, csv, re
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode,r.stdout.strip(),r.stderr[:500])
assert r.returncode==0
with open(w/'results.csv',newline='') as f: rows=list(csv.DictReader(f))
note=(w/'decision_note.md').read_text()
print('csv rows',len(rows),'note word count',len(re.findall(r"\b[\w’'-]+\b",note)))
print('artifacts',[(x.name,x.stat().st_size) for x in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])
print('scale row',next(x for x in rows if x['check']=='Scale / offset'))
