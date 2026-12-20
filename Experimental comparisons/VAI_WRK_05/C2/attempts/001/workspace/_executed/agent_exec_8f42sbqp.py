import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
p=subprocess.run([sys.executable,W+'/analysis.py',D,W],capture_output=True,text=True,timeout=300)
print('exit',p.returncode); print(p.stdout[-5000:]); print(p.stderr[-4000:])