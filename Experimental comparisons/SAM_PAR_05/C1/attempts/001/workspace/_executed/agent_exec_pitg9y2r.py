import os,subprocess,sys
ws=os.environ['AGENT_WORKSPACE'];r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True,timeout=600)
print('exit',r.returncode,'stdout',r.stdout[-5000:],'stderr',r.stderr[-3000:])