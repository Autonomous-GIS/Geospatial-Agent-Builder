import os, subprocess, sys, csv
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True,timeout=240)
print(r.returncode,r.stdout.strip(),r.stderr[-1000:])
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ('results.csv','decision_note.md','analysis.py')])
print('note words',len(open(os.path.join(w,'decision_note.md')).read().split()))
print('CSV rows',len(list(csv.DictReader(open(os.path.join(w,'results.csv'))))))