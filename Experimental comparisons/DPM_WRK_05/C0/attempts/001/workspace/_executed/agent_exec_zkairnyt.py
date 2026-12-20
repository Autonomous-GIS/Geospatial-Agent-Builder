import os, subprocess, sys, time
p=subprocess.run([sys.executable,os.environ['AGENT_WORKSPACE']+'/analysis.py'],capture_output=True,text=True,timeout=300)
print('code',p.returncode,'stdout',p.stdout[-2000:],'stderr',p.stderr[-4000:])