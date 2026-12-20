import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,w+'/analysis.py'],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:4000])