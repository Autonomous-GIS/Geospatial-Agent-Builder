import os, subprocess
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
r=subprocess.run(['python',p],capture_output=True,text=True,timeout=180); print(r.returncode,r.stdout,r.stderr[:3000])