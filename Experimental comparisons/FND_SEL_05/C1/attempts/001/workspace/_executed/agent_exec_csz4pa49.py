import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True,cwd=w)
print('rc',p.returncode,'\n',p.stdout,'\nERR',p.stderr[:3000])