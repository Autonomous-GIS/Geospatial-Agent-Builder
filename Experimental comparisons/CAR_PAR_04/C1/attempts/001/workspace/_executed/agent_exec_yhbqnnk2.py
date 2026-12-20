import os,subprocess,sys
ws=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],cwd=ws,capture_output=True,text=True); print(p.returncode,p.stdout,p.stderr)