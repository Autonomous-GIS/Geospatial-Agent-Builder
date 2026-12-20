import os, subprocess, sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); r=subprocess.run([sys.executable,p],capture_output=True,text=True,env=os.environ)
print(r.returncode,r.stdout,r.stderr[:3000])