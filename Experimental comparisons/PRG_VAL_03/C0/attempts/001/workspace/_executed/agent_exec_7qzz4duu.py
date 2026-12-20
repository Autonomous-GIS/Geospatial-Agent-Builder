import os,subprocess,sys
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=120)
print('exit',r.returncode,'stdout\n',r.stdout,'stderr\n',r.stderr)
for fn in ['results.csv','decision_note.md']:
 q=os.environ['AGENT_WORKSPACE']+'/'+fn
 print('\n',fn,os.path.getsize(q)); print(open(q).read())