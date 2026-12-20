import os, subprocess, sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True)
print('return',r.returncode,'stdout',r.stdout[-5000:],'stderr',r.stderr[-3000:])