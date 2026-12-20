import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
p=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True,timeout=300)
print('exit',p.returncode); print(p.stdout);print(p.stderr[-4000:])