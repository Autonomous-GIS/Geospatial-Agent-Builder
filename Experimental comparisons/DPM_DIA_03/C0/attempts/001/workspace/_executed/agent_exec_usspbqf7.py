import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:3000])
for f in ['results.csv','decision_note.md','analysis.py']:
 p=os.path.join(ws,f); print(f,os.path.getsize(p) if os.path.exists(p) else 'MISSING')
if r.returncode==0:
 print(open(os.path.join(ws,'decision_note.md')).read())
 print('\nCSV head:\n','\n'.join(open(os.path.join(ws,'results.csv')).read().splitlines()[:20]))