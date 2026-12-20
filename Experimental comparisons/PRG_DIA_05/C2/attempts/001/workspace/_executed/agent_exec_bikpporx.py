import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
p=subprocess.run([sys.executable,'analysis.py','--data-dir',data,'--output',os.path.join(ws,'results.csv')],cwd=ws,text=True,capture_output=True)
print('analysis return',p.returncode,'stdout',p.stdout,'stderr',p.stderr[:3000])
