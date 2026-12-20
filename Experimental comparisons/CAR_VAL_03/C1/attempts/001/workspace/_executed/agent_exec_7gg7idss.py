import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True)
print('code',r.returncode,'stdout\n',r.stdout,'stderr\n',r.stderr[:4000])