import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py'),'--data-dir',data,'--output-dir',ws],capture_output=True,text=True)
print('code',r.returncode,'stdout',r.stdout[-4000:],'stderr',r.stderr[-2000:])