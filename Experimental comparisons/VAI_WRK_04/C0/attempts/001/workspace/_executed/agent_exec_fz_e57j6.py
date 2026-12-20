import os,sys,subprocess,csv,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print(p.returncode,p.stdout,'STDERR',p.stderr[:500])
note=(W/'decision_note.md').read_text(); print('note words',len(note.split())); print(note)
with (W/'tract_reconciliation.csv').open() as f:
 rows=list(csv.DictReader(f))
print('CSV rows',len(rows),'scopes', {s:sum(r['scope']==s for r in rows) for s in set(r['scope'] for r in rows)})
print('last rows',rows[-2:])
print('files',[(x.name,x.stat().st_size) for x in W.iterdir() if x.is_file() and x.name in ['analysis.py','decision_note.md','tract_reconciliation.csv']])
