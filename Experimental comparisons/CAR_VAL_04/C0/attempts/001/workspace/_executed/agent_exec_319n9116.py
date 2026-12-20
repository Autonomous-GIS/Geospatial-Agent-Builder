import subprocess,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py');r=subprocess.run(['python',p],capture_output=True,text=True,timeout=300)
print('rc',r.returncode,'out',r.stdout[-800:],'err',r.stderr[-1000:])