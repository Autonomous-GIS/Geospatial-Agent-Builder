import os,subprocess
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run(['python',os.path.join(w,'analysis.py')],cwd=w,capture_output=True,text=True); print(p.returncode,p.stdout,p.stderr[:2000])