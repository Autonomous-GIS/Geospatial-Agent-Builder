import os, subprocess
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
r=subprocess.run(['python',p],capture_output=True,text=True,env=os.environ,timeout=120)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:2000])