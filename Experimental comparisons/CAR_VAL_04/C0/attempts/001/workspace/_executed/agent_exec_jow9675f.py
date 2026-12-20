import subprocess,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
r=subprocess.run(['python',p],capture_output=True,text=True,timeout=300)
print('exit',r.returncode,'stdout',r.stdout[-3000:],'stderr',r.stderr[-3000:])