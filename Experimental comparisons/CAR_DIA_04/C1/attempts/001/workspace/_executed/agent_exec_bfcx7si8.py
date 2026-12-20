import os, subprocess, sys
r=subprocess.run([sys.executable,os.environ['AGENT_WORKSPACE']+'/analysis.py'],capture_output=True,text=True)
print('code',r.returncode); print(r.stdout); print(r.stderr[-3000:])