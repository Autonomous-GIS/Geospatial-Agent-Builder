import os, subprocess, sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True,env=os.environ)
print('exit',r.returncode); print('stdout',r.stdout); print('stderr',r.stderr[:3000])