import os,sys,subprocess
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True,timeout=300)
print(p.returncode,p.stderr[-1500:]); print(p.stdout[:1200])