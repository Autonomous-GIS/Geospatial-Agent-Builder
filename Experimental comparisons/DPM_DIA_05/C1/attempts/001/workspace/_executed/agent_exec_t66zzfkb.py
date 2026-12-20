import os, subprocess, sys
p=subprocess.run([sys.executable,os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True,timeout=300)
print('exit',p.returncode,'stdout',p.stdout[-4000:],'stderr',p.stderr[-3000:])