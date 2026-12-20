import os,subprocess,sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=120)
print('rc',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:5000])