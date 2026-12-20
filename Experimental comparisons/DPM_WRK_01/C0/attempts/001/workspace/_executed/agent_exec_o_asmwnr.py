import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,w+'/build_services.py','--data-dir',d,'--output-dir',w],capture_output=True,text=True)
print('exit',r.returncode); print(r.stdout); print(r.stderr[-5000:])