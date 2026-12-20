import os,subprocess,sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=240)
print('exit',r.returncode,'stdout',r.stdout[-4500:],'stderr',r.stderr[-1000:])