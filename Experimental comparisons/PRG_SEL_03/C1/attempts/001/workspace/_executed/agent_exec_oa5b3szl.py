import os,subprocess
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run(['python',os.path.join(w,'analysis.py')],capture_output=True,text=True,timeout=180)
print(r.returncode,r.stdout,r.stderr[:1000])