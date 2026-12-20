import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True,timeout=120)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:2000])
for f in ('results.csv','decision_note.md','analysis.py'):
 p=os.path.join(ws,f); print(f,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else None)
if os.path.exists(os.path.join(ws,'results.csv')):
 print(open(os.path.join(ws,'results.csv')).read())