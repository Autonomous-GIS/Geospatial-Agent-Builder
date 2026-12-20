import os,subprocess,sys
ws=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[:1000])