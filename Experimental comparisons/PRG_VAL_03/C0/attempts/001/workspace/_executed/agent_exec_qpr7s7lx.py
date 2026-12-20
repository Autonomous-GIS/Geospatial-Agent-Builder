import os,subprocess,sys
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=120)
print('exit',r.returncode,'out',r.stdout,'err-tail',r.stderr[-900:])
for fn in ['results.csv','decision_note.md']:
 print('\n'+fn+'\n'+open(os.environ['AGENT_WORKSPACE']+'/'+fn).read())