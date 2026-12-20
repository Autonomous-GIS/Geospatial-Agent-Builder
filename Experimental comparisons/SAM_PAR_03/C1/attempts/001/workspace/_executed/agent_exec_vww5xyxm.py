import os, subprocess, sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True)
print(r.stdout); print('STDERR',r.stderr); print('exit',r.returncode)