import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
p=subprocess.run([sys.executable,os.path.join(ws,'build_services.py'),'--input-dir',data,'--output-dir',ws],capture_output=True,text=True)
print('exit',p.returncode); print(p.stdout); print(p.stderr[-3000:])