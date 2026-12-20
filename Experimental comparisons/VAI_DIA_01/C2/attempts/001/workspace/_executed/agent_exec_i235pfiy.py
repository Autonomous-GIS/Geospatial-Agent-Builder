import os, subprocess, sys, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[:3000])
for n in ['coverage_audit.csv','coverage_map.png','decision_note.md','analysis.py']:
 q=w/n; print(n,q.exists(),q.stat().st_size if q.exists() else None)
