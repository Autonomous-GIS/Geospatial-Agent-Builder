import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True,timeout=120)
print('exit',p.returncode); print(p.stdout); print(p.stderr)
