import os,subprocess
w=os.environ['AGENT_WORKSPACE']; root=os.environ['AGENT_DATA_DIR']
p=subprocess.run(['python',os.path.join(w,'analysis.py'),root,w],capture_output=True,text=True,timeout=300)
print('exit',p.returncode); print(p.stdout); print(p.stderr[:3000])