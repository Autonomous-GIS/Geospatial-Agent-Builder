import os,subprocess,sys
ws=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True,timeout=600)
print('exit',r.returncode,'stdout:\n',r.stdout[-10000:],'stderr:\n',r.stderr[-4000:])