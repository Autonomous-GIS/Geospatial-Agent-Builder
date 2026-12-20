import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],capture_output=True,text=True,timeout=300)
print('rc',r.returncode); print(r.stdout); print(r.stderr[:3000])