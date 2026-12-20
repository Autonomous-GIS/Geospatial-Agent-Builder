import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True,timeout=300)
print('exit',r.returncode); print(r.stdout); print(r.stderr[-4000:])