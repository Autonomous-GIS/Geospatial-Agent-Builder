import os, subprocess, sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=120)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:2000])
