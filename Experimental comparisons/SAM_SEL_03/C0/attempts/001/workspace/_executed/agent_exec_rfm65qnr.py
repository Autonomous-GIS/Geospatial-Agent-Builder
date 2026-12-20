import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[:2000])