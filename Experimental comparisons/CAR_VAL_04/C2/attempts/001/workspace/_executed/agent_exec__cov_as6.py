import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],capture_output=True,text=True,timeout=240)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[-3000:])