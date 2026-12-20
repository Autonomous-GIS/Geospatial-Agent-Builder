import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
p=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,p.stdout,p.stderr[:2000])