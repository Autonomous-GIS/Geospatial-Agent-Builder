import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,os.path.join(w,'analysis.py'),'--data-dir',d],capture_output=True,text=True,timeout=240)
print('exit',r.returncode,'stdout',r.stdout[-5000:],'stderr',r.stderr[-3000:])