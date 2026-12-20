import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
p=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],cwd=ws,capture_output=True,text=True)
print('rc',p.returncode,'stdout',p.stdout,'stderr',p.stderr[-3000:])