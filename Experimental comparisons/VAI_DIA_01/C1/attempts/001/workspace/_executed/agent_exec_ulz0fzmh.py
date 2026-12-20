import os,subprocess,sys
ws=os.environ['AGENT_WORKSPACE']; p=os.path.join(ws,'analysis.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=120)
print('exit',r.returncode,'out',r.stdout,'err',r.stderr[-2000:])