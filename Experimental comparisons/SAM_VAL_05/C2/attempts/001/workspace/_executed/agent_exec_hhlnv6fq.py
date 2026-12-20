import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,w+'/analysis.py','--data-dir',os.environ['AGENT_DATA_DIR'],'--out-dir',w],capture_output=True,text=True,timeout=240)
print('rc',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:4000])
