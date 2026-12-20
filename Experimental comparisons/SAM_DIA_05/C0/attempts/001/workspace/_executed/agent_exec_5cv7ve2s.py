import os, subprocess,sys
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True,timeout=180);print(p.returncode,p.stdout,p.stderr[:2000])
