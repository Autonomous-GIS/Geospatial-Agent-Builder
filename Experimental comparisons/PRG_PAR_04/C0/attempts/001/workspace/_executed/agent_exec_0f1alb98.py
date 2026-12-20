import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True,timeout=240)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-3000:])