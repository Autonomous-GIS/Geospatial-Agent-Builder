import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']
p=subprocess.run([sys.executable,w+'/king_elevation.py','--out-dir',w],capture_output=True,text=True,timeout=120)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[:3000])
